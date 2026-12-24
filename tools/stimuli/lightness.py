"""Lightness, colour and completion illusions."""
import numpy as np

from .core import Canvas, stimulus


@stimulus({"same_surround": "both surrounds dark: targets stay visible, no difference expected"})
def simultaneous_contrast(target_a=0.5, target_b=0.5, dark=0.1, light=0.9, target_size=2.0,
                          size=(14.0, 7.0), ppd=40, control=None):
    """a on the dark side (looks lighter), b on the light side."""
    if control:
        light = dark
    c = Canvas(size, ppd, dark)
    c.rect(c.w / 4, 0, c.w / 2, c.h, light)
    for x, l in ((-c.w / 4, target_a), (c.w / 4, target_b)):
        c.rect(x, 0, target_size, target_size, l)
    q = target_size - 2 / ppd
    return c, dict(mask_a=c.rect_mask(-c.w / 4, 0, q, q), mask_b=c.rect_mask(c.w / 4, 0, q, q))


def _white(c, period, patch_h, n_cycles, flank_mix, dark, light, ta, tb):
    bar = period / 2
    n = int(n_cycles) // 2 * 2
    h = c.h - 1.0
    for k in range(2 * n):                   # dark, light, dark, light ... from the left
        x, left = (k - n + 0.5) * bar, k < n
        own, target_side = (dark, True) if k % 2 == 0 else (light, False)
        if left and not target_side:
            own = (1 - flank_mix) * light + flank_mix * dark
        if not left and target_side:
            own = (1 - flank_mix) * dark + flank_mix * light
        c.rect(x, 0, bar, h, own)
    ka = n // 2 // 2 * 2                      # an even (dark) bar near the middle of the left half
    kb = 2 * n - 1 - ka                       # mirror position: a light bar
    m = {}
    for key, k, l in (("a", ka, ta), ("b", kb, tb)):
        x = (k - n + 0.5) * bar
        c.rect(x, 0, bar, patch_h, l)
        m["mask_" + key] = c.rect_mask(x, 0, bar - 2 / c.ppd, patch_h - 2 / c.ppd)
    return m


@stimulus({"no_grating": "all bars at 0.6 x bg: patches stay visible on a uniform panel"})
def white(target_a=0.5, target_b=0.5, period=1.0, patch_h=2.0, n_cycles=10, flank_mix=0.0,
          dark=0.0, light=1.0, bg=0.5, size=(12.0, 8.0), ppd=40, control=None):
    """White's effect. a replaces part of a DARK bar (looks lighter), b part of a LIGHT bar.

    flank_mix 0 -> 1 turns the neighbouring bars into the colour of the bar that carries the patch,
    i.e. White's effect becomes ordinary simultaneous contrast with identical patches.
    Caution: near flank_mix 0.5 the flanks match the patch luminance and the patch loses its sides.
    """
    if control:
        dark = light = 0.6 * bg
    c = Canvas(size, ppd, bg)
    return c, _white(c, period, patch_h, n_cycles, flank_mix, dark, light, target_a, target_b)


@stimulus({"no_grating": "bars removed"})
def munker(target=(0.55, 0.12, 0.10), inducer_1=(0.05, 0.10, 0.60), inducer_2=(0.85, 0.75, 0.05),
           period=1.0, patch_h=2.4, n_cycles=10, bg=(0.5, 0.5, 0.5), size=(12.0, 8.0), ppd=40,
           control=None):
    """Colour version of White's effect (linear RGB). a sits on an inducer_1 bar between inducer_2."""
    c = Canvas(size, ppd, np.array(bg))
    i1, i2 = (np.array(bg),) * 2 if control else (np.array(inducer_1), np.array(inducer_2))
    return c, _white(c, period, patch_h, n_cycles, 0.0, i1, i2, target, target)


@stimulus({"no_inducer": "inducing grating contrast 0"})
def grating_induction(sf=0.25, contrast=0.9, test_h=1.0, inducer_h=3.0, mean=0.5, bg=0.5,
                      size=(16.0, 9.0), ppd=30, control=None):
    """Uniform horizontal test strip between sinusoidal gratings; looks like a counterphase grating."""
    contrast = 0.0 if control else contrast
    c = Canvas(size, ppd, bg)
    c.rect(0, 0, c.w, 2 * inducer_h + test_h,
           lambda X, Y: mean * (1 + contrast * np.sin(2 * np.pi * sf * X)))
    c.rect(0, 0, c.w, test_h, mean)
    X, Y = c.grid()
    inner = (np.abs(Y) < test_h / 2 - 1 / ppd) & (np.abs(X) < 1.0 / sf)
    s = np.sin(2 * np.pi * sf * X)
    return c, dict(mask_a=inner & (s < -0.92), mask_b=inner & (s > 0.92))


@stimulus({"wavy_streets": "streets follow a sine curve; widths and crossings are kept"})
def hermann_scintillating(block=1.1, street=0.3, n=6, block_lum=0.0, street_lum=1.0, disk_r=0.0,
                          disk_lum=1.0, wave_amp=0.0, size=11.0, ppd=40, control=None):
    """Hermann grid (disk_r=0, street_lum=1) to scintillating grid (disk_r~0.2, street_lum~0.3).

    a = street midpoints, b = crossings (or the disks on them), which look darker in the Hermann grid.
    """
    if control == "wavy_streets" and wave_amp == 0:
        wave_amp = 0.16 * (block + street)
    p = block + street
    c = Canvas(size, ppd, block_lum)
    cs = (np.arange(int(n)) - (n - 1) / 2) * p
    k = 2 * np.pi / p

    def cov(X, Y):
        def st(U, V):
            slope = wave_amp * k * np.cos(k * (V - cs[0]))
            d = np.min([np.abs(U - x0 - wave_amp * np.sin(k * (V - cs[0]))) for x0 in cs], 0)
            return np.clip(0.5 - (d / np.sqrt(1 + slope ** 2) - street / 2) * ppd, 0, 1)
        return np.maximum(st(X, Y), st(Y, X))
    c.paint(cov, street_lum)
    a = np.zeros(c.img.shape, bool)
    b = a.copy()
    q = 0.6 * street
    inner = cs[1:-1]
    for x0 in cs:
        for y0 in cs:
            if disk_r > 0:
                c.disk(x0, y0, disk_r, disk_lum)
            if x0 in inner and y0 in inner:
                b |= c.disk_mask(x0, y0, q / 2)
                a |= c.disk_mask(x0 + p / 2, y0, q / 2) | c.disk_mask(x0, y0 + p / 2, q / 2)
    return c, dict(mask_a=a, mask_b=b, crossings=[(x, y) for x in cs for y in cs])


@stimulus({"flat": "inducers at the ramp's mean luminance, no gradient"})
def glare(ramp=1.0, n_arms=8, target_r=1.0, arm_len=2.0, arm_fill=0.6, ramp_dark=0.1, ramp_light=0.95,
          target_lum=0.95, bg=0.95, size=(14.0, 7.0), ppd=40, control=None):
    """Central target inside radial luminance ramps. a: brightening toward the target (looks to glow).
    b: the reversed ramp. ramp in -1..1 scales the gradient; 0 = flat arms of the same mean."""
    ramp = 0.0 if control else ramp
    c = Canvas(size, ppd, bg)
    mid, amp = (ramp_dark + ramp_light) / 2, (ramp_light - ramp_dark) / 2
    geo = {}
    for key, cx, s in (("a", -c.w / 4, 1), ("b", c.w / 4, -1)):
        def fn(X, Y, cx=cx, s=s):
            r, t = np.hypot(X - cx, Y), np.arctan2(Y, X - cx)
            u = np.clip((r - target_r) / arm_len, 0, 1)
            arm = np.abs(((t * n_arms / (2 * np.pi) + 0.5) % 1) - 0.5) < arm_fill / 2
            on = arm & (r >= target_r) & (r <= target_r + arm_len)
            return np.where(on, mid + s * ramp * amp * (1 - 2 * u), np.nan)
        lay = c.field(lambda X, Y: np.nan_to_num(fn(X, Y), nan=bg))
        half = c.grid()[0] * np.sign(cx) > 0
        c.img = np.where(half, lay, c.img)
        c.disk(cx, 0, target_r, target_lum)
        geo["mask_" + key] = c.disk_mask(cx, 0, target_r - 0.1)
    return c, geo


@stimulus({"no_edge": "uniform field"})
def cornsweet(edge_contrast=0.5, decay=0.8, mean=0.5, panel=(9.0, 5.0), bg=0.2, size=(12.0, 7.0),
              ppd=40, control=None):
    """Craik-O'Brien-Cornsweet edge. a = side of the bright cusp (whole half looks lighter)."""
    k = 0.0 if control else edge_contrast
    c = Canvas(size, ppd, bg)
    c.rect(0, 0, *panel, lambda X, Y: mean * (1 - k * np.sign(X) * np.exp(-np.abs(X) / decay)))
    x = panel[0] / 2 - 0.8
    return c, dict(mask_a=c.rect_mask(-x, 0, 1, panel[1] / 2), mask_b=c.rect_mask(x, 0, 1, panel[1] / 2))


@stimulus({"rotated_out": "each inducer's mouth faces outward: no illusory figure",
           "closed": "mouths closed by a thin arc: weakens the illusory contour, keeps the edges"})
def kanizsa(n_sides=4, side=4.0, support=0.5, mouth_rotation=0.0, inducer_lum=0.0, bg=0.8,
            closing_width=0.08, size=10.0, ppd=40, control=None):
    """Pac-man inducers at polygon corners. support = inducer-edge length / side length (0..1).

    mouth_rotation (deg, alternating sign) bends the figure: 'fat' / 'thin' shapes.
    a = just inside the illusory edges' midpoints, b = just outside.
    """
    c = Canvas(size, ppd, bg)
    n = int(n_sides)
    r = support * side / 2
    R = side / (2 * np.sin(np.pi / n))
    half = 90 * (n - 2) / n                       # half of the interior angle
    a0 = 90 if n % 2 else 45 if n == 4 else 90
    ang = a0 + 360 * np.arange(n) / n
    for i, t in enumerate(np.deg2rad(ang)):
        cx, cy = R * np.cos(t), R * np.sin(t)
        face = t + (0 if control == "rotated_out" else np.pi) + np.deg2rad(mouth_rotation) * (-1) ** i

        def cov(X, Y):
            dx, dy = X - cx, Y - cy
            rho = np.hypot(dx, dy)
            th = np.abs((np.arctan2(dy, dx) - face + np.pi) % (2 * np.pi) - np.pi)
            wedge = rho * np.sin(np.clip(th - np.deg2rad(half), -np.pi / 2, np.pi / 2))
            return np.clip(0.5 + (r - rho) * ppd, 0, 1) * np.clip(0.5 + wedge * ppd, 0, 1)
        c.paint(cov, inducer_lum, (cx - r, cx + r, cy - r, cy + r))
        if control == "closed":
            c.arc(cx, cy, r - closing_width / 2, np.rad2deg(face), half, closing_width / 2, inducer_lum)
    ap = R * np.cos(np.pi / n)
    A = np.zeros(c.img.shape[:2], bool)
    B = A.copy()
    for t in np.deg2rad(ang + 180 / n):
        A |= c.disk_mask((ap - .3) * np.cos(t), (ap - .3) * np.sin(t), 0.2)
        B |= c.disk_mask((ap + .3) * np.cos(t), (ap + .3) * np.sin(t), 0.2)
    return c, dict(mask_a=A, mask_b=B, inducer_r=r, support=support)


@stimulus({"no_fringe": "inner line removed", "same_line": "both lines in the outer colour"})
def watercolour(radius=3.0, wave_amp=0.45, wave_n=14, line_width=0.1, outer=(0.10, 0.02, 0.20),
                inner=(0.95, 0.45, 0.10), gap=0.0, bg=(1.0, 1.0, 1.0), size=10.0, ppd=60, control=None):
    """Closed wavy double contour. A pale tint of the inner line's colour spreads over the inside.

    a = inside, b = outside; both are physically the background colour.
    """
    c = Canvas(size, ppd, np.array(bg))

    def dist(X, Y):
        r, t = np.hypot(X, Y), np.arctan2(Y, X)
        rb = radius + wave_amp * np.sin(wave_n * t)
        db = wave_amp * wave_n * np.cos(wave_n * t) / np.maximum(rb, 0.1)
        return (r - rb) / np.sqrt(1 + db ** 2)
    w = line_width / 2
    if control != "no_fringe":
        c.sdf(lambda X, Y: np.abs(dist(X, Y) + w + gap / 2) - w, outer if control else inner)
    c.sdf(lambda X, Y: np.abs(dist(X, Y) - w - gap / 2) - w, outer)
    X, Y = c.grid()
    out = radius + wave_amp + 0.4
    return c, dict(mask_a=c.disk_mask(0, 0, radius - wave_amp - 0.5),
                   mask_b=(np.hypot(X, Y) > out) & (np.hypot(X, Y) < out + 0.5))


def equiluminant(hue, chroma, lum):
    """Linear RGB at luminance `lum`; hue angle (deg) in an ad-hoc red-green / blue-yellow plane.

    Equal luminance only for the nominal sRGB weights: calibrate and use DKL or LMS axes in a study.
    """
    w = np.array([0.2126, 0.7152, 0.0722])
    rg = np.array([1, -w[0] / w[1], 0])
    by = np.array([-0.25, -0.25, (w[0] + w[1]) * 0.25 / w[2]]) / 3
    h = np.deg2rad(hue)
    return lum * (1 + chroma * (np.cos(h) * rg + np.sin(h) * by))


@stimulus({"neutral_surround": "inducer equals the background (keeps task, target and response bias)"})
def disk_in_surround(target=(0.5, 0.5, 0.5), inducer=(1.0, 1.0, 1.0), target_d=1.0, inducer_d=8.0,
                     contour=0.04, noise_rms=0.0, seed=0, bg=(0.5, 0.5, 0.5), size=10.0, ppd=40,
                     control=None):
    """One target disk with a thin dark contour, centred in a uniform inducer (linear RGB).

    noise_rms: pixel-block luminance noise (0.1 deg blocks, SD relative to 1) added to everything, for
    lowering the visibility of long presentations.
    """
    c = Canvas(size, ppd, np.array(bg))
    c.disk(0, 0, inducer_d / 2, np.array(bg if control else inducer))
    c.disk(0, 0, target_d / 2, np.array(target))
    if contour:
        c.ring(0, 0, target_d / 2, contour, 0.0 * np.array(bg))
    if noise_rms:
        b = max(1, int(round(0.1 * ppd)))
        n = -(-c.img.shape[0] // b)
        z = np.random.default_rng(seed).normal(0, noise_rms, (n, n))
        c.img = c.img + np.kron(z, np.ones((b, b)))[:c.img.shape[0], :c.img.shape[1], None]
    return c, dict(mask_target=c.disk_mask(0, 0, target_d / 2 - contour))


@stimulus()
def noise_mask(diameter=8.0, block=0.2, contrast=1.0, colour=False, mean=0.5, seed=0, size=10.0, ppd=40):
    """Random-block mask with the background's mean luminance, for ending visible persistence."""
    c = Canvas(size, ppd, (mean,) * 3)
    b = max(1, int(round(block * ppd)))
    n = -(-c.img.shape[0] // b)
    z = np.random.default_rng(seed).choice([-1.0, 1.0], (n, n, 3 if colour else 1))
    z = np.kron(z, np.ones((b, b, 1)))[:c.img.shape[0], :c.img.shape[1]]
    X, Y = c.grid()
    c.img = np.where((np.hypot(X, Y) < diameter / 2)[..., None], mean * (1 + contrast * z), c.img)
    return c, dict()
