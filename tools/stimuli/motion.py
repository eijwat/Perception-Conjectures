"""Motion illusions and moving displays. Movies are (T, H, W) arrays with fps set."""
import numpy as np

from .core import Canvas, stimulus


@stimulus({"symmetric": "both intermediate greys equal: no direction in the luminance order"})
def peripheral_drift(asymmetry=1.0, dark=0.0, light=1.0, mid=0.4, grey_step=0.25, layout="rings",
                     n_cells=20, n_rings=5, r_min=1.2, r_max=5.4, alternate=True, cell_w=1.2,
                     strip_h=1.0, bg=0.4, size=12.0, ppd=40, control=None):
    """Static four-step luminance pattern: black, dark grey, white, light grey (repeating).

    The usual illusory drift runs black -> dark grey -> white -> light grey, best in the periphery.
    asymmetry: +1 as described, 0 symmetric (black, mid, white, mid), -1 mirror order.
    layout 'rings' (counter-clockwise = +) or 'strip' (one horizontal row, + = rightward).
    """
    asymmetry = 0.0 if control else asymmetry
    seq = np.array([dark, mid - asymmetry * grey_step, light, mid + asymmetry * grey_step])
    c = Canvas(size, ppd, bg)
    if layout == "strip":
        img = c.field(lambda X, Y: np.where(np.abs(Y) < strip_h / 2,
                                            seq[(np.floor(X / cell_w * 4)).astype(int) % 4], bg))
        return img, dict(sequence=seq, direction=np.sign(asymmetry), period=cell_w)
    q = np.log(r_max / r_min) / n_rings

    def fn(X, Y):
        r, t = np.hypot(X, Y), np.arctan2(Y, X)
        ring = np.floor(np.log(np.maximum(r, 1e-6) / r_min) / q).astype(int)
        s = np.where(alternate & (ring % 2 == 1), -1, 1)
        k = np.floor(s * t / (2 * np.pi) * n_cells * 4 + (ring % 2) * 2).astype(int) % 4
        return np.where((ring >= 0) & (ring < n_rings), seq[k], bg)
    return c.field(fn), dict(sequence=seq, direction=np.sign(asymmetry))


@stimulus({"same_orientation": "centre pattern equals the surround pattern"})
def ouchi(check_long=1.0, check_short=0.25, center_r=1.8, dark=0.0, light=1.0, path=((0.0, 0.0),),
          fps=60.0, size=10.0, ppd=40, control=None):
    """Elongated checks: horizontal in the surround, vertical in the central disk.

    path: whole-image displacement (deg) per frame, e.g. simulated eye drift. One entry = a still.
    """
    c = Canvas(size, ppd, dark)

    def chk(X, Y, w, h):
        return np.where((np.floor(X / w) + np.floor(Y / h)) % 2 == 0, light, dark)

    def frame(dx, dy):
        def fn(X, Y):
            X, Y = X - dx, Y - dy
            cen = chk(X, Y, check_short, check_long) if control is None else chk(X, Y, check_long, check_short)
            return np.where(np.hypot(X, Y) < center_r, cen, chk(X, Y, check_long, check_short))
        return c.field(fn)
    fr = np.stack([frame(*p) for p in path])
    geo = dict(mask_center=c.disk_mask(0, 0, center_r - 0.4),
               mask_surround=c.disk_mask(0, 0, size / 2 - 0.5) & ~c.disk_mask(0, 0, center_r + 0.4))
    return (fr[0], geo) if len(fr) == 1 else (fr, geo, fps)


def _rot(yaw, pitch):
    a, b = np.deg2rad([yaw, pitch])
    ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    return rx @ ry


@stimulus({"unambiguous": "far edges are cut where near edges cross them, and drawn fainter"})
def necker(side=3.5, yaw=25.0, pitch=20.0, depth_cue=0.0, line_width=0.08, line_lum=0.0, bg=1.0,
           n_frames=1, speed=60.0, fps=60.0, size=9.0, ppd=40, control=None):
    """Orthographic wire cube. depth_cue 0..1 fades edges that touch the farthest corner (z toward viewer).

    n_frames > 1 rotates it about the vertical axis at `speed` deg/s (direction is then ambiguous).
    """
    depth_cue = 0.75 if (control and depth_cue == 0) else depth_cue
    V = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * side / 2
    E = [(i, j) for i in range(8) for j in range(i + 1, 8) if np.sum(V[i] != V[j]) == 1]
    out = []
    for f in range(int(n_frames)):
        c = Canvas(size, ppd, bg)
        P = V @ _rot(yaw + speed * f / fps, pitch).T
        far = int(np.argmin(P[:, 2]))
        for i, j in sorted(E, key=lambda e: far not in e):   # far edges first
            isfar = far in (i, j)
            if control and not isfar:
                d = P[j, :2] - P[i, :2]
                c.line(P[i, :2] + 0.08 * d, P[j, :2] - 0.08 * d, line_width * 4, bg)
            c.line(P[i, :2], P[j, :2], line_width, line_lum + (bg - line_lum) * (depth_cue if isfar else 0))
        out.append(c.img)
    geo = dict(period_frames=360 * fps / speed if speed else None)
    return (out[0], geo) if n_frames == 1 else (np.stack(out), geo, fps)


@stimulus({"flat_shuffle": "same dot speeds, start positions shuffled: no rigid 3-D shape",
           "translation": "all dots move at one constant speed"})
def structure_from_motion(shape="cylinder", n_dots=250, radius=3.0, height=6.0, dot_r=0.07, speed=90.0,
                          perspective=0.0, depth_shade=0.0, lifetime=0, n_frames=60, fps=60.0,
                          dot_lum=1.0, bg=0.1, seed=0, size=8.0, ppd=30, control=None):
    """Dots on a rotating transparent cylinder or sphere; rotation direction is ambiguous at 0 cues.

    perspective: radius / viewing distance (0 = orthographic). depth_shade 0..1 dims far dots.
    lifetime: dot life in frames (0 = unlimited). speed in deg of rotation per second, + = front
    surface moves right.
    """
    rng = np.random.default_rng(seed)

    def new(n):
        th = rng.uniform(0, 2 * np.pi, n)
        y = rng.uniform(-1, 1, n)
        rho = np.sqrt(1 - y ** 2) if shape == "sphere" else np.ones(n)
        return th, y * (radius if shape == "sphere" else height / 2), rho * radius
    n = int(n_dots)
    th, y, rho = new(n)
    age = rng.integers(0, lifetime, n) if lifetime else np.zeros(n, int)
    dx0 = rng.uniform(-radius, radius, n)
    w = np.deg2rad(speed) / fps
    c0 = Canvas(size, ppd, bg)
    T = int(n_frames)
    fr, X = np.empty((T,) + c0.img.shape), np.empty((T, n))
    for t in range(T):
        x, z = rho * np.sin(th), rho * np.cos(th)
        if control == "flat_shuffle":
            x = (x + dx0 + radius) % (2 * radius) - radius
        if control == "translation":
            x = (dx0 + radius + t * w * radius * 2 / np.pi) % (2 * radius) - radius
        k = 1 / (1 - perspective * z / radius)
        c = Canvas(size, ppd, bg)
        for i in range(n):
            sh = 1 - depth_shade * (1 - z[i] / radius) / 2
            c.disk(x[i] * k[i], y[i] * k[i], dot_r * k[i], bg + (dot_lum - bg) * sh)
        fr[t], X[t] = c.img, x * k
        th = th + w
        if lifetime:
            age += 1
            old = age >= lifetime
            nt, ny, nr = new(n)
            th, y, rho = np.where(old, nt, th), np.where(old, ny, y), np.where(old, nr, rho)
            age[old] = 0
    return fr, dict(dot_x=X), fps


@stimulus({"stationary": "the 'moving' bar stands still at the flash position"})
def flash_lag(speed=8.0, flash_offset=0.0, trajectory="continuous", duration=0.6, flash_frames=1,
              bar=(0.25, 1.0), lum=1.0, bg=0.1, fps=120.0, size=(12.0, 4.0), ppd=30, control=None):
    """Upper bar moves right; lower bar flashes at mid-movie, physically aligned + flash_offset.

    trajectory: continuous | initiated (motion starts at the flash) | terminated (bar disappears
    after the flash) | reversed (motion turns back at the flash).
    A bar that looks AHEAD of the flash means the usual flash-lag effect.
    """
    T = int(round(duration * fps)) // 2 * 2 + 1
    f0 = T // 2
    t = (np.arange(T) - f0) / fps
    x = speed * t
    x = {"continuous": x, "initiated": np.where(t < 0, np.nan, x),
         "terminated": np.where(t > (flash_frames - 1) / fps + 1e-9, np.nan, x),
         "reversed": -speed * np.abs(t)}[trajectory]
    if control:
        x = np.where(np.isnan(x), np.nan, 0.0)
    fr = []
    for i in range(T):
        c = Canvas(size, ppd, bg)
        if not np.isnan(x[i]):
            c.rect(x[i], 0.8, *bar, lum)
        if f0 <= i < f0 + flash_frames:
            c.rect(flash_offset, -0.8, *bar, lum)
        fr.append(c.img)
    return np.stack(fr), dict(t=t, x=x, flash_t=0.0, flash_x=flash_offset, trajectory=trajectory), fps


@stimulus({"counterphase": "two opposite gratings: flicker without net direction"})
def drifting_grating(sf=1.0, tf=6.0, direction=0.0, contrast=0.8, mean=0.5, duration=0.5, fps=60.0,
                     size=(6.0, 6.0), ppd=20, control=None):
    """Sinusoid drifting toward `direction` (deg)."""
    c = Canvas(size, ppd, mean)
    X, Y = c.grid()
    d = np.deg2rad(direction)
    u = 2 * np.pi * sf * (X * np.cos(d) + Y * np.sin(d))
    ts = 2 * np.pi * tf * np.arange(int(round(duration * fps))) / fps
    if control:
        fr = [mean * (1 + contrast * np.cos(u) * np.cos(t)) for t in ts]
    else:
        fr = [mean * (1 + contrast * np.cos(u - t)) for t in ts]
    return np.stack(fr), dict(speed=tf / sf), fps


@stimulus({"no_step": "pattern does not move"})
def stepping_noise(step=0.25, frames_per_step=3, reverse_contrast=False, bar_w=0.125, contrast=0.8,
                   mean=0.5, duration=0.5, fps=60.0, seed=0, size=(8.0, 2.0), ppd=24, control=None):
    """Random vertical bars jumping right by `step` deg. reverse_contrast=True gives reverse phi."""
    rng = np.random.default_rng(seed)
    c = Canvas(size, ppd, mean)
    s = 0.0 if control else step
    bars = rng.choice([-1.0, 1.0], 4096)
    fr = []
    for f in range(int(round(duration * fps))):
        k = f // int(frames_per_step)
        v = bars[(np.floor((c.x - k * s) / bar_w + 1e-6)).astype(int) % 4096] * contrast
        if reverse_contrast and k % 2:
            v = -v
        fr.append(np.repeat(mean * (1 + v)[None], len(c.y), 0))
    return np.stack(fr), dict(step=s), fps
