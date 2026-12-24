"""Pictures whose frame of comparison differs from pair to pair (C0002), and pairs of equal partners
whose noise is set separately (C0003). Three targets A (top), B (lower left), C (lower right) lie on one
circle around the fixation point, so eccentricity and pair distance are the same for every pair."""
import numpy as np
from scipy.ndimage import gaussian_filter

from .core import Canvas, stimulus

ANGLES = np.deg2rad([90, 210, 330])


def _checks(c, rng, cell, lo, hi):
    X, Y = c.grid()
    return rng.uniform(lo, hi, (80, 80))[np.floor(X / cell).astype(int) % 80, np.floor(Y / cell).astype(int) % 80]


def _finish(c, img, pts, targets, r, ring, control, rng, cell):
    """Control: keep the whole checks around each target pixel for pixel; every other check of the board
    gets a flat luminance drawn from the rest of the original, so no seam, shadow or layer edge is left."""
    if control:
        X, Y = c.grid()
        i, j = np.floor(X / cell).astype(int), np.floor(Y / cell).astype(int)
        near = np.min([np.hypot((i + .5) * cell - x, (j + .5) * cell - y) for x, y in pts], 0) < ring
        img = np.where(near, img, rng.choice(img[~near], (80, 80))[i % 80, j % 80])
    c.img = img
    masks = {}
    for name, (x, y), l in zip("ABC", pts, targets):
        c.disk(x, y, r, l)
        masks["mask_" + name] = c.disk_mask(x, y, r - 0.05)
    return c, dict(points=pts, target_r=r, **masks)


@stimulus({"one_frame": "same targets and immediate surrounds (whole checks to at least 1 deg), rest repainted as one evenly lit board"})
def three_illumination(targets=(0.42, 0.20, 0.16), shadow=0.35, blur=0.2, r=0.7, ecc=3.4, ring=1.6,
                       cell=0.8, seed=0, size=(12.0, 10.0), ppd=40, control=None):
    """A, B on one board, B in shadow; C on another board in the same shadow.
    A-B: same board, other light. B-C: same light, other board. C-A: both differ."""
    rng = np.random.default_rng(seed)
    c = Canvas(size, ppd, 0.5)
    pts = [(ecc * np.cos(a), ecc * np.sin(a)) for a in ANGLES]
    X, Y = c.grid()
    seam = X - 0.85 - 0.28 * (Y + 1.7)
    refl = np.where(seam < 0, _checks(c, rng, cell, .4, .95), _checks(c, rng, cell, .08, .4))
    refl = np.where(np.abs(seam) < 0.09, 0.03, refl)
    light = shadow + (1 - shadow) * gaussian_filter((Y > 0.8 + 0.04 * X).astype(float), blur * ppd, mode="nearest")
    return _finish(c, refl * light, pts, targets, r, ring, control, rng, cell)


@stimulus({"one_frame": "same targets and immediate surrounds (whole checks to at least 1 deg), rest repainted as one board"})
def three_layers(targets=(0.20, 0.40, 0.50), dark=0.35, haze=0.4, haze_add=0.33, layer_r=2.3, r=0.7,
                 ecc=3.4, ring=1.6, cell=0.8, seed=1, size=(12.0, 10.0), ppd=40, control=None):
    """One board; A lies under a dark clear filter, B in plain view, C under a bright haze."""
    rng = np.random.default_rng(seed)
    c = Canvas(size, ppd, 0.5)
    pts = [(ecc * np.cos(a), ecc * np.sin(a)) for a in ANGLES]
    img = _checks(c, rng, cell, .15, .95)
    X, Y = c.grid()
    img = np.where(np.hypot(X - pts[0][0], Y - pts[0][1]) < layer_r, img * dark, img)
    img = np.where(np.hypot(X - pts[2][0], Y - pts[2][1]) < layer_r, img * haze + haze_add, img)
    return _finish(c, img, pts, targets, r, ring, control, rng, cell)


def _polygon(c, pts, lum, ss=4):
    from PIL import Image, ImageDraw
    H, W = c.img.shape
    im = Image.new("L", (W * ss, H * ss), 0)
    ImageDraw.Draw(im).polygon([((x + c.w / 2) * c.ppd * ss, (c.h / 2 - y) * c.ppd * ss) for x, y in pts], fill=255)
    cov = np.asarray(im, float).reshape(H, ss, W, ss).mean((1, 3)) / 255
    c.img = c.img * (1 - cov) + cov * lum


@stimulus({"cut": "the bar joining C and A is cut open, so the object becomes possible"})
def three_penrose(diameters=(1.0, 1.0, 1.0), hole=1.1, bar=0.95, faces=(0.75, 0.45, 0.22), ball_lum=0.95,
                  cut=1.0, bg=0.6, size=(12.0, 10.5), ppd=40, control=None):
    """Shaded impossible triangle with a ball resting on each corner face. Targets differ in SIZE."""
    c = Canvas(size, ppd, bg)
    shift = np.array([0, -0.75])
    n = [np.array([np.cos(a), np.sin(a)]) for a in np.deg2rad([30, 150, 270])]

    def meet(k, j, m, i):                       # side k at offset j bars, side m at offset i bars
        return np.linalg.solve(np.stack([n[k % 3], n[m % 3]]), [hole + j * bar, hole + i * bar])
    for k in range(3):
        p = meet(k + 1, 1, k + 2, 2)
        d = np.array([-n[k][1], n[k][0]])       # along side k
        q = p + d * bar / (n[(k + 1) % 3] @ d)
        _polygon(c, [v + shift for v in (meet(k, 0, k - 1, 0), meet(k, 0, k + 1, 1), p, q,
                                         meet(k + 1, 2, k, 1), meet(k, 1, k - 1, 0))], faces[k])
    pts = [tuple(meet(k, .5, k + 1, 1.5) + shift) for k in range(3)]       # top, lower left, lower right
    if control:                                 # side 0 (right) joins C and A
        m, d = n[0] * (hole + bar) + shift, np.array([-n[0][1], n[0][0]])
        for a, b, l in ((-cut / 2, cut / 2, bg), (cut / 2, cut / 2 + .12, .1)):
            _polygon(c, [m + n[0] * u * (bar + .05) + d * v for u, v in ((-1, a), (1, a), (1, b), (-1, b))], l)
    masks = {}
    for name, (x, y), D in zip("ABC", pts, diameters):
        R = D / 2
        c.sdf(lambda X, Y: (np.hypot((X - x - .25 * R) / 1.15, (Y - y + .75 * R) / .45) - R) * .45, 0.05,
              (x - 2 * R, x + 2 * R, y - 2 * R, y + R), opacity=0.55)        # contact shadow
        c.disk(x, y, R, lambda X, Y: ball_lum * np.clip(1 - .75 * np.hypot(X - x + .35 * R, Y - y - .35 * R) / (1.6 * R), .1, 1))
        masks["mask_" + name] = c.disk_mask(x, y, R)
    return c, dict(points=pts, diameters=list(diameters), **masks)


COLOURS = ((0.85, 0.25, 0.10), (0.05, 0.42, 0.75))


@stimulus({"part1_alone": "second part absent", "part2_alone": "first part absent"})
def two_motions(directions=(75.0, 105.0), jitter=(0.0, 0.0), layout="overlap", n_dots=(120, 120), speed=4.0,
                dot_r=0.06, radius=4.0, inner=2.0, colours=COLOURS, n_frames=30, fps=60.0, bg=0.08, seed=0,
                size=9.0, ppd=30, control=None):
    """Two dot fields of equal standing, told apart by colour only.

    jitter: SD (deg) of each dot's own fixed direction around its field's direction, set per field; the
    mean direction is corrected so that it equals `directions` exactly. layout 'overlap' or 'center_ring'.
    """
    rng = np.random.default_rng(seed)
    P, V, col, where = [], [], [], []
    for k in range(2):
        z = rng.normal(0, jitter[k], n_dots[k])
        a = np.deg2rad(z)
        z = np.deg2rad(directions[k]) + a - np.arctan2(np.sin(a).sum(), np.cos(a).sum())
        P.append(rng.uniform(-radius, radius, (n_dots[k], 2)))
        V.append(speed / fps * np.stack([np.cos(z), np.sin(z)], 1))
        col += [colours[k]] * n_dots[k]
        where += [k] * n_dots[k]
        if control == f"part{2 - k}_alone":
            where[-n_dots[k]:] = [-1] * n_dots[k]
    P, V, where = np.concatenate(P), np.concatenate(V), np.array(where)
    fr = []
    for _ in range(int(n_frames)):
        c = Canvas(size, ppd, (bg,) * 3)
        for i in rng.permutation(len(P)):
            d = np.hypot(*P[i])
            ok = d < radius if layout == "overlap" else (d < inner - .15 if where[i] == 0 else inner + .15 < d < radius)
            if ok and where[i] >= 0:
                c.disk(*P[i], dot_r, np.array(col[i]))
        fr.append(c.img)
        P = (P + V + radius) % (2 * radius) - radius
    return np.stack(fr), dict(directions=directions, jitter=jitter, velocities=V, field=where), fps


@stimulus({"part1_alone": "ring absent", "part2_alone": "disk absent"})
def two_orientations(orientations=(82.5, 97.5), bandwidth=(4.0, 4.0), sf=2.0, sf_octaves=0.5, contrast=0.25,
                     inner=1.8, radius=4.0, gap=0.1, bg=0.5, seed=0, size=9.0, ppd=40, control=None):
    """Disk and ring of band-passed noise. bandwidth: SD (deg) of the orientation content of each part."""
    c = Canvas(size, ppd, bg)
    rng = np.random.default_rng(seed)
    n = c.img.shape
    fx, fy = np.fft.fftfreq(n[1]) * ppd, -np.fft.fftfreq(n[0])[:, None] * ppd
    f = np.hypot(fx, fy) + 1e-9
    X, Y = c.grid()
    d = np.hypot(X, Y)
    for k, m in enumerate((d < inner - gap / 2, (d > inner + gap / 2) & (d < radius))):
        th = (np.degrees(np.arctan2(fy, fx)) - (orientations[k] - 90) + 90) % 180 - 90
        G = np.exp(-.5 * (np.log2(f / sf) / sf_octaves) ** 2 - .5 * (th / bandwidth[k]) ** 2)
        z = np.fft.ifft2(np.fft.fft2(rng.normal(size=n)) * G).real
        if control != f"part{2 - k}_alone":
            c.img = np.where(m, bg * (1 + contrast * z / z[m].std()), c.img)
    return c, dict(orientations=orientations, bandwidth=bandwidth)
