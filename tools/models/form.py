"""Baselines for orientation, length and size. Simplified implementations for quick predictions."""
import numpy as np
from scipy.ndimage import gaussian_filter

from .brightness import _luma


def _yx(stim):
    H, W = stim.image.shape[:2]
    p = stim.ppd
    return ((H - 1) / 2 - np.arange(H)) / p, (np.arange(W) - (W - 1) / 2) / p


def local_orientation(img, ppd, sigma, weight):
    """Dominant contour orientation (deg, -90..90) from Gaussian-derivative energy at scale sigma,
    pooled with `weight`; second value = coherence 0..1."""
    z = _luma(img)
    s = sigma * ppd
    gx = gaussian_filter(z, s, order=(0, 1))
    gy = -gaussian_filter(z, s, order=(1, 0))
    a, b, c = (gx * gx * weight).sum(), (gy * gy * weight).sum(), (gx * gy * weight).sum()
    th = 0.5 * np.degrees(np.arctan2(2 * c, a - b)) + 90
    return (th + 90) % 180 - 90, float(np.hypot(a - b, 2 * c) / (a + b + 1e-12))


def line_tilt(stim, sigma=0.08, half_width=0.1, margin=1.0, dog=False):
    """Mean predicted tilt (deg) of nominally horizontal lines, signed by the element sign.

    + = tilt toward the elements (Fraser-like), - = away (Zollner-like). For cafe_wall,
    + = up-right where the lower row is shifted right. dog=True first applies a DoG of scale sigma.
    """
    y, x = _yx(stim)
    z = _luma(stim.image)
    if dog:
        z = gaussian_filter(z, sigma * stim.ppd) - gaussian_filter(z, 2 * sigma * stim.ppd)
    out = []
    for ln in stim.geometry["lines"]:
        w = (np.exp(-0.5 * ((y - ln["y"]) / half_width) ** 2)[:, None]
             * (np.abs(x) < min(ln["length"], x[-1] * 2) / 2 - margin)[None])
        out.append(local_orientation(z, stim.ppd, sigma, w)[0] * ln["element_sign"])
    return float(np.mean(out))


def endpoint_length(stim, key, sigma=0.35):
    """Bar length from the centroids of (blurred) ink around its two ends."""
    y, x = _yx(stim)
    z = np.abs(_luma(stim.image) - np.median(_luma(stim.image)))
    pts = []
    for ex, ey in stim.geometry[key]["ends"]:
        w = np.exp(-((x[None] - ex) ** 2 + (y[:, None] - ey) ** 2) / (2 * sigma ** 2)) * z
        pts.append((w * x[None]).sum() / w.sum())
    return float(pts[1] - pts[0])


def length_effect(stim, sigma=0.35):
    """a - b predicted length difference in percent of the physical length (a minus b removed)."""
    la, lb = stim.geometry["a"]["length"], stim.geometry["b"]["length"]
    return 100 * ((endpoint_length(stim, "a", sigma) - la) - (endpoint_length(stim, "b", sigma) - lb)) / la


def blob_size(stim, key, scales=np.geomspace(0.25, 1.6, 33)):
    """Target diameter from the scale of the strongest scale-normalised centre response.

    Scale-normalised Laplacian of Gaussian at the target centre; an isolated disk of radius r
    peaks at sigma = r / sqrt(2).
    """
    y, x = _yx(stim)
    cx, cy = stim.geometry[key]["center"]
    z = np.median(_luma(stim.image)) - _luma(stim.image)
    r2 = (x[None] - cx) ** 2 + (y[:, None] - cy) ** 2
    # neighbours of the other figure are excluded: use the target's half of the display only
    z = z * ((x * np.sign(cx) > 0)[None] if cx else 1)
    resp = np.array([(z * (1 - r2 / (2 * s * s)) * np.exp(-r2 / (2 * s * s))).sum() / (np.pi * s * s)
                     for s in scales])
    k = int(np.argmax(resp))
    ls = np.log(scales)
    if 0 < k < len(scales) - 1:
        a, b, c = resp[k - 1:k + 2]
        best = ls[k] + 0.5 * (a - c) / (a - 2 * b + c) * (ls[1] - ls[0])
    else:
        best = ls[k]
    return float(2 * np.sqrt(2) * np.exp(best))


def size_effect(stim):
    """a - b predicted diameter difference, percent."""
    a, b = blob_size(stim, "a"), blob_size(stim, "b")
    return 100 * (a - b) / (2 * stim.geometry["a"]["radius"])


def orientation_repulsion(test, inducer, tuning=20.0, inhibition_width=25.0, strength=0.6):
    """Perceived minus physical test orientation (deg) after orientation-domain inhibition.

    A population tuned to all orientations (Gaussian, SD `tuning`) is divided by 1 + strength *
    (Gaussian around the inducer). Decoded by the population vector. + = counter-clockwise.
    """
    p = np.arange(0, 180, 1.0)

    def d(a, b):
        return (a - b + 90) % 180 - 90
    r = np.exp(-0.5 * (d(p, test) / tuning) ** 2)
    r = r / (1 + strength * np.exp(-0.5 * (d(p, inducer) / inhibition_width) ** 2))
    v = (r * np.exp(2j * np.deg2rad(p))).sum()
    return float(d(np.degrees(np.angle(v)) / 2, test))


def poggendorff_offset(stim, **kw):
    """Offset (deg) of the right segment that should look aligned if the transversal's orientation
    is repelled from the parallels while its contact points are seen correctly. <0 = lowered."""
    g = stim.geometry
    ori = 90 - g["angle"]
    seen = ori + orientation_repulsion(ori, 90.0, **kw)
    return float(g["gap"] * (np.tan(np.deg2rad(seen)) - np.tan(np.deg2rad(ori))))
