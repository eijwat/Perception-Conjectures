"""Canvas, Stimulus container, registry and export helpers.

Conventions
-----------
* Lengths are in degrees of visual angle, origin at the image centre, x right, y UP.
* Angles are in degrees, counter-clockwise from +x.
* Image values are LINEAR relative luminance in 0..1 (or linear RGB). `to_srgb8` applies the
  sRGB curve for ordinary monitors; on a calibrated display use your own lookup table.
* `geometry["mask_a"]` / `["mask_b"]` mark two physically identical targets. By convention `a` is
  the one that people usually see as lighter / longer / larger, so a positive (a - b) model output
  means "same direction as the usual human report".
"""
from __future__ import annotations

import functools
import inspect
import json
from dataclasses import dataclass, field

import numpy as np

REGISTRY: dict = {}


# ---------------------------------------------------------------- container
@dataclass
class Stimulus:
    name: str
    image: np.ndarray            # (H,W), (H,W,3) or, if fps is set, (T,H,W) or (T,H,W,3)
    ppd: float
    params: dict = field(default_factory=dict)
    geometry: dict = field(default_factory=dict)
    control: str | None = None
    fps: float | None = None

    @property
    def is_movie(self):
        return self.fps is not None

    def record(self) -> dict:
        """JSON-safe description (put it in the trial log so a stimulus can be regenerated)."""
        def clean(v):
            if isinstance(v, np.ndarray):
                return None if v.dtype == bool else v.tolist()
            if isinstance(v, np.generic):
                return v.item()
            if isinstance(v, dict):
                return {k: clean(x) for k, x in v.items() if not k.startswith("mask")}
            if isinstance(v, (list, tuple)):
                return [clean(x) for x in v]
            return v
        return dict(name=self.name, control=self.control, ppd=self.ppd, fps=self.fps,
                    shape=list(self.image.shape), params=clean(self.params),
                    geometry=clean(self.geometry))

    def save(self, path, gamma="srgb"):
        """PNG for a still, GIF for a movie (GIF timing is unreliable: previews only)."""
        from PIL import Image
        if not self.is_movie:
            Image.fromarray(to_srgb8(self.image, gamma)).save(path)
        else:
            fr = [Image.fromarray(to_srgb8(f, gamma)) for f in self.image]
            fr[0].save(path, save_all=True, append_images=fr[1:],
                       duration=max(20, round(1000 / self.fps)), loop=0)


def to_srgb8(img, gamma="srgb"):
    x = np.clip(np.asarray(img, float), 0, 1)
    if gamma == "srgb":
        x = np.where(x <= 0.0031308, 12.92 * x, 1.055 * x ** (1 / 2.4) - 0.055)
    elif gamma != "linear":
        x = x ** (1 / float(gamma))
    return np.round(x * 255).astype(np.uint8)


# ---------------------------------------------------------------- registry
def stimulus(controls: dict | None = None):
    """Decorator: records every parameter, checks the control name, wraps the output.

    The decorated function returns (canvas_or_array, geometry) or (array, geometry, fps).
    """
    controls = controls or {}

    def deco(fn):
        sig = inspect.signature(fn)

        @functools.wraps(fn)
        def wrapper(*args, **kw):
            b = sig.bind(*args, **kw)
            b.apply_defaults()
            p = dict(b.arguments)
            ctl = p.get("control")
            if ctl is not None and ctl not in controls:
                raise ValueError(f"{fn.__name__}: unknown control {ctl!r}; choose from {list(controls)}")
            out = fn(**p)
            img, geo = out[0], out[1]
            fps = out[2] if len(out) > 2 else None
            if isinstance(img, Canvas):
                img = img.img
            p.pop("control", None)
            return Stimulus(fn.__name__, np.clip(img, 0, 1), p["ppd"], p, geo, ctl, fps)

        wrapper.controls = controls
        REGISTRY[fn.__name__] = wrapper
        return wrapper
    return deco


def make(name, **params) -> Stimulus:
    if params.get("control") is None and not REGISTRY[name].controls:
        params.pop("control", None)              # generators without controls accept control=None here
    return REGISTRY[name](**params)


def from_record(rec) -> Stimulus:
    """Rebuild a stimulus from Stimulus.record() (dict or JSON string)."""
    rec = json.loads(rec) if isinstance(rec, str) else rec
    kw = dict(rec["params"])
    if REGISTRY[rec["name"]].controls:
        kw["control"] = rec["control"]
    return make(rec["name"], **kw)


# ---------------------------------------------------------------- canvas
def _cov1d(u, half, ppd):
    """Exact fraction of a pixel centred on u covered by the interval [-half, half]."""
    u, h = u * ppd, half * ppd
    return np.clip(np.minimum(u + 0.5, h) - np.maximum(u - 0.5, -h), 0, 1)


class Canvas:
    def __init__(self, size=12.0, ppd=40, bg=0.5):
        w, h = (size, size) if np.isscalar(size) else size
        self.ppd = float(ppd)
        nx, ny = int(round(w * ppd)), int(round(h * ppd))
        self.x = (np.arange(nx) - (nx - 1) / 2) / ppd
        self.y = ((ny - 1) / 2 - np.arange(ny)) / ppd
        self.w, self.h = nx / ppd, ny / ppd
        bg = np.asarray(bg, float)
        self.img = np.ones((ny, nx) + bg.shape) * bg

    # -- helpers
    def grid(self):
        return np.meshgrid(self.x, self.y)

    def _window(self, bbox):
        if bbox is None:
            return slice(None), slice(None)
        x0, x1, y0, y1 = bbox
        m = 1.5 / self.ppd
        ix = np.flatnonzero((self.x >= x0 - m) & (self.x <= x1 + m))
        iy = np.flatnonzero((self.y >= y0 - m) & (self.y <= y1 + m))
        if not len(ix) or not len(iy):
            return None
        return slice(iy[0], iy[-1] + 1), slice(ix[0], ix[-1] + 1)

    def paint(self, cov_fn, lum, bbox=None, opacity=1.0):
        """Blend `lum` (value, RGB, or function of X,Y) with coverage cov_fn(X, Y) in 0..1."""
        win = self._window(bbox)
        if win is None or opacity <= 0:
            return self
        X, Y = np.meshgrid(self.x[win[1]], self.y[win[0]])
        c = cov_fn(X, Y) * opacity
        v = np.asarray(lum(X, Y) if callable(lum) else lum, float)
        if self.img.ndim == 3:
            c = c[..., None]
            if v.ndim == 2:
                v = v[..., None]
        self.img[win] = self.img[win] * (1 - c) + v * c
        return self

    def sdf(self, fn, lum, bbox=None, opacity=1.0):
        """Fill the region where the signed distance fn(X, Y) (deg) is negative."""
        return self.paint(lambda X, Y: np.clip(0.5 - fn(X, Y) * self.ppd, 0, 1), lum, bbox, opacity)

    # -- shapes
    def rect(self, cx, cy, w, h, lum, angle=0.0, opacity=1.0):
        a = np.deg2rad(angle)
        c, s = np.cos(a), np.sin(a)
        rx = abs(c) * w / 2 + abs(s) * h / 2
        ry = abs(s) * w / 2 + abs(c) * h / 2

        def cov(X, Y):
            u, v = (X - cx) * c + (Y - cy) * s, -(X - cx) * s + (Y - cy) * c
            return _cov1d(u, w / 2, self.ppd) * _cov1d(v, h / 2, self.ppd)
        return self.paint(cov, lum, (cx - rx, cx + rx, cy - ry, cy + ry), opacity)

    def line(self, p, q, width, lum, opacity=1.0):
        (x0, y0), (x1, y1) = p, q
        return self.rect((x0 + x1) / 2, (y0 + y1) / 2, np.hypot(x1 - x0, y1 - y0), width, lum,
                         np.rad2deg(np.arctan2(y1 - y0, x1 - x0)), opacity)

    def disk(self, cx, cy, r, lum, opacity=1.0):
        return self.sdf(lambda X, Y: np.hypot(X - cx, Y - cy) - r, lum,
                        (cx - r, cx + r, cy - r, cy + r), opacity)

    def ring(self, cx, cy, r, width, lum, opacity=1.0):
        R = r + width / 2
        return self.paint(lambda X, Y: _cov1d(np.hypot(X - cx, Y - cy) - r, width / 2, self.ppd),
                          lum, (cx - R, cx + R, cy - R, cy + R), opacity)

    def arc(self, cx, cy, r, mid, half_extent, half_width, lum, opacity=1.0):
        """Round-ended arc. half_extent 0 gives a disk, 180 a full ring."""
        R, a = r + half_width, np.deg2rad(half_extent)

        def sd(X, Y):
            dx, dy = X - cx, Y - cy
            t = np.arctan2(dy, dx) - np.deg2rad(mid)
            t = np.abs((t + np.pi) % (2 * np.pi) - np.pi)
            rho = np.hypot(dx, dy)
            end = np.hypot(rho * np.cos(t - a) - r, rho * np.sin(t - a))
            return np.where(t <= a, np.abs(rho - r), end) - half_width
        return self.sdf(sd, lum, (cx - R, cx + R, cy - R, cy + R), opacity)

    def field(self, fn, ss=3):
        """Evaluate fn(X, Y) -> luminance on the whole canvas, averaging ss x ss samples per pixel."""
        o = ((np.arange(ss) - (ss - 1) / 2) / ss) / self.ppd
        X, Y = self.grid()
        return sum(fn(X + dx, Y + dy) for dx in o for dy in o) / ss ** 2

    # -- masks (pixel centres; not antialiased)
    def rect_mask(self, cx, cy, w, h):
        X, Y = self.grid()
        return (np.abs(X - cx) < w / 2) & (np.abs(Y - cy) < h / 2)

    def disk_mask(self, cx, cy, r):
        X, Y = self.grid()
        return np.hypot(X - cx, Y - cy) < r


# ---------------------------------------------------------------- safety
def safety_check(stim, luminance_white=1.0):
    """Conservative screen for flicker and strong stripes. NOT a certified photosensitivity test.

    flashes_per_s : largest number of opposing luminance-change pairs (each >= 10 % of maximum
                    relative luminance, darker state < 0.8) in any one-second window, counted for
                    blocks that together cover >= 25 % of the image.
    stripes       : dominant spatial frequency (cpd), its share of the non-DC power, RMS contrast.
    """
    img = np.asarray(stim.image, float) * luminance_white
    if img.ndim == 4 or img.ndim == 3 and not stim.is_movie:
        img = img @ np.array([0.2126, 0.7152, 0.0722])
    out, warn = {}, []
    if stim.is_movie:
        T, H, W = img.shape
        b = max(1, int(stim.ppd // 4))
        small = img[:, :H // b * b, :W // b * b].reshape(T, H // b, b, W // b, b).mean((2, 4))
        flat = small.reshape(T, -1)
        times = [[] for _ in range(flat.shape[1])]
        for j in range(flat.shape[1]):
            v, ext, d = flat[:, j], flat[0, j], 0
            for t in range(1, T):            # track extrema; a reversal >= 0.1 is one transition
                if d >= 0 and v[t] > ext or d <= 0 and v[t] < ext:
                    if d == 0 and abs(v[t] - ext) >= 0.1:
                        times[j].append(t); d = np.sign(v[t] - ext); ext = v[t]
                    elif d != 0:
                        ext = v[t]
                elif d != 0 and abs(v[t] - ext) >= 0.1 and min(v[t], ext) < 0.8:
                    times[j].append(t); d = -d; ext = v[t]
        win = int(np.ceil(stim.fps))
        best = 0.0
        for s in range(0, max(1, T - win + 1), max(1, win // 8)):
            n = np.array([sum(s <= t < s + win for t in tt) for tt in times]) // 2
            best = max(best, float(np.quantile(n, 0.75)))
        out["flashes_per_s"] = best
        out["flashes_per_s_if_looped"] = looped = best * max(1.0, win / T)
        if best <= 3 < looped:
            warn.append("short movie: more than 3 flashes per second if it is repeated without a pause")
        if best > 3:
            warn.append("more than 3 flashes per second over >= 25 % of the image")
        frame = img[0]
    else:
        frame = img
    f = frame - frame.mean()
    P = np.abs(np.fft.rfft2(f * np.hanning(f.shape[0])[:, None] * np.hanning(f.shape[1]))) ** 2
    fr = np.hypot(np.fft.fftfreq(f.shape[0])[:, None], np.fft.rfftfreq(f.shape[1])) * stim.ppd
    k = np.unravel_index(P.argmax(), P.shape)
    near = P[max(0, k[0] - 2):k[0] + 3, max(0, k[1] - 2):k[1] + 3].sum()
    out.update(peak_cpd=float(fr[k]), stripe_share=float(near / max(P.sum(), 1e-12)),
               rms_contrast=float(f.std() / max(frame.mean(), 1e-6)))
    if 1 <= out["peak_cpd"] <= 8 and out["stripe_share"] > 0.15 and out["rms_contrast"] > 0.3:
        warn.append("high-contrast stripes at 1-8 cpd: can cause discomfort or trigger seizures")
    out["warnings"] = warn
    return out
