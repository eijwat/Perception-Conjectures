"""Length, size, position and orientation illusions."""
import numpy as np

from .core import Canvas, stimulus


@stimulus({"vertical_fins": "fins at 90 deg on both shafts: same ink, no direction",
           "no_fins": "shafts only"})
def muller_lyer(shaft_a=5.0, shaft_b=5.0, tilt=45.0, fin_len=1.2, sep=4.0, line_width=0.08,
                line_lum=0.0, bg=1.0, size=12.0, ppd=40, control=None):
    """Two horizontal shafts. a (top) has fins opening outward by `tilt` from vertical, b inward.

    tilt runs continuously through 0 (vertical fins) to negative values (illusion reversed).
    """
    if control == "vertical_fins":
        tilt = 0.0
    c = Canvas(size, ppd, bg)
    geo = {}
    for key, L, y, s in (("a", shaft_a, sep / 2, 1), ("b", shaft_b, -sep / 2, -1)):
        c.line((-L / 2, y), (L / 2, y), line_width, line_lum)
        if control != "no_fins":
            t = np.deg2rad(s * tilt)
            for side in (-1, 1):
                for v in (-1, 1):
                    c.line((side * L / 2, y), (side * (L / 2 + fin_len * np.sin(t)),
                                               y + v * fin_len * np.cos(t)), line_width, line_lum)
        geo[key] = dict(ends=[(-L / 2, y), (L / 2, y)], length=L)
    return c, geo


@stimulus({"parallel": "rails made parallel (same mean gap)", "no_rails": "bars only"})
def ponzo(bar_a=2.4, bar_b=2.4, convergence=16.0, mid_gap=4.6, bar_sep=5.0, rail_len=10.0,
          line_width=0.08, line_lum=0.0, bg=1.0, size=12.0, ppd=40, control=None):
    """Rails converge upward, each `convergence` deg from vertical. a = upper bar."""
    if control == "parallel":
        convergence = 0.0
    c = Canvas(size, ppd, bg)
    t = np.tan(np.deg2rad(convergence))
    if mid_gap / 2 - rail_len / 2 * t < 0:
        raise ValueError("rails cross: reduce convergence or rail_len")
    if control != "no_rails":
        h = rail_len / 2
        for s in (-1, 1):
            c.line((s * (mid_gap / 2 + h * t), -h), (s * (mid_gap / 2 - h * t), h), line_width, line_lum)
    geo = {}
    for key, L, y in (("a", bar_a, bar_sep / 2), ("b", bar_b, -bar_sep / 2)):
        c.line((-L / 2, y), (L / 2, y), 1.5 * line_width, line_lum)
        geo[key] = dict(ends=[(-L / 2, y), (L / 2, y)], length=L)
    return c, geo


@stimulus({"no_inducers": "targets only", "same_inducers": "b gets the inducers of a"})
def ebbinghaus(r_a=0.7, r_b=0.7, n_a=8, n_b=6, inducer_a=0.22, inducer_b=0.75, gap_a=0.15,
               gap_b=0.55, ring_morph=0.0, ring_width=0.08, target_lum=0.0, inducer_lum=0.0,
               bg=1.0, sep=6.4, size=(14.0, 7.0), ppd=40, control=None):
    """Ebbinghaus (ring_morph=0) to Delboeuf (ring_morph=1), continuously.

    Each inducer disk stretches into an arc until the arcs close into a thin ring. The edge-to-edge
    gap between target and inducer stays constant, so only the inducer's form changes.
    a (left): small, near inducers. b (right): large, far inducers.
    """
    c = Canvas(size, ppd, bg)
    if control == "same_inducers":
        n_b, inducer_b, gap_b = n_a, inducer_a, gap_a
    geo, m = {}, ring_morph
    for key, cx, r, n, ri, gap in (("a", -sep / 2, r_a, n_a, inducer_a, gap_a),
                                   ("b", sep / 2, r_b, n_b, inducer_b, gap_b)):
        hw = (1 - m) * ri + m * ring_width / 2
        d = r + gap + hw
        if control != "no_inducers":
            for k in range(int(n)):
                c.arc(cx, 0, d, 360 * k / n, m * 180 / n, hw, inducer_lum)
        c.disk(cx, 0, r, target_lum)
        geo[key] = dict(center=(cx, 0.0), radius=r, inducer_center_dist=d)
    return c, geo


@stimulus({"no_parallels": "oblique segments only"})
def poggendorff(angle=40.0, gap=2.0, offset=0.0, seg_len=3.0, parallel_len=8.0, line_width=0.08,
                line_lum=0.0, bg=1.0, size=12.0, ppd=40, control=None):
    """Vertical parallels; transversal rises to the right, `angle` deg from the vertical.

    offset = vertical displacement of the right segment (0 = truly collinear). The right segment
    usually looks too high, so the aligned setting is usually negative. angle=90 is a control.
    """
    c = Canvas(size, ppd, bg)
    a = np.deg2rad(angle)
    dx, dy = np.sin(a), np.cos(a)
    slope = dy / dx
    if control != "no_parallels":
        for s in (-1, 1):
            c.line((s * gap / 2, -parallel_len / 2), (s * gap / 2, parallel_len / 2), line_width, line_lum)
    L, R = (-gap / 2, -gap / 2 * slope), (gap / 2, gap / 2 * slope + offset)
    c.line((L[0] - seg_len * dx, L[1] - seg_len * dy), L, line_width, line_lum)
    c.line(R, (R[0] + seg_len * dx, R[1] + seg_len * dy), line_width, line_lum)
    return c, dict(left_end=L, right_end=R, true_offset=offset, angle=angle, gap=gap)


@stimulus({"perpendicular": "elements at 90 deg to the line", "no_elements": "main lines only"})
def zollner(hatch_angle=30.0, hatch_len=1.1, hatch_width=0.08, hatch_spacing=0.45, n_lines=5,
            line_sep=2.0, line_len=10.0, main_opacity=1.0, main_width=0.08, line_tilt=0.0,
            alternate_lines=True, polarity_contrast=0.0, line_lum=0.0, bg=1.0, size=12.0, ppd=40,
            control=None):
    """Horizontal lines crossed by short elements at `hatch_angle` to the line.

    With main_opacity=0, small hatch_angle and polarity_contrast=1 (odd elements change from line_lum
    to 1) on a grey bg this is a straight Fraser twisted cord. Zollner lines look rotated AWAY from
    the elements, cords look rotated TOWARD them. line_tilt physically tilts each line (sign follows
    its elements) so that the effect can be nulled.
    """
    c = Canvas(size, ppd, bg)
    lines = []
    for i in range(int(n_lines)):
        y0 = (i - (n_lines - 1) / 2) * line_sep
        s = -1 if (alternate_lines and i % 2) else 1
        tilt = s * line_tilt
        d = np.array([np.cos(np.deg2rad(tilt)), np.sin(np.deg2rad(tilt))])
        if main_opacity > 0:
            c.line(np.array([0, y0]) - d * line_len / 2, np.array([0, y0]) + d * line_len / 2,
                   main_width, line_lum, main_opacity)
        ang = 90.0 if control == "perpendicular" else hatch_angle
        if control != "no_elements":
            n = int(line_len / hatch_spacing)
            for k in range(n):
                p = np.array([0, y0]) + d * (k - (n - 1) / 2) * hatch_spacing
                lum = line_lum if k % 2 == 0 else line_lum + polarity_contrast * (1 - line_lum)
                c.rect(p[0], p[1], hatch_len, hatch_width, lum, tilt + s * ang)
        lines.append(dict(y=y0, element_sign=s, tilt=tilt, length=line_len))
    return c, dict(lines=lines)


@stimulus({"no_surround": "centre only", "parallel_surround": "surround at the centre's orientation"})
def tilt_illusion(center_ori=90.0, surround_angle=15.0, sf=1.5, contrast=0.8, center_r=1.5,
                  surround_r=5.0, gap=0.1, phase=0.0, bg=0.5, noise_rms=0.0, seed=0,
                  size=12.0, ppd=40, control=None):
    """Sinusoidal centre and annular surround. Surround ori = center_ori + surround_angle."""
    c = Canvas(size, ppd, bg)
    if control == "parallel_surround":
        surround_angle = 0.0

    def g(ori):
        t = np.deg2rad(ori + 90)
        return lambda X, Y: bg * (1 + contrast * np.cos(
            2 * np.pi * sf * (X * np.cos(t) + Y * np.sin(t)) + np.deg2rad(phase)))
    if control != "no_surround":
        c.disk(0, 0, surround_r, g(center_ori + surround_angle))
        c.disk(0, 0, center_r + gap, bg)
    c.disk(0, 0, center_r, g(center_ori))
    if noise_rms:                                # 0.1 deg blocks, to lower visibility
        b = max(1, int(round(0.1 * ppd)))
        n = -(-c.img.shape[0] // b)
        z = np.random.default_rng(seed).normal(0, noise_rms, (n, n))
        c.img = c.img + np.kron(z, np.ones((b, b)))[:c.img.shape[0], :c.img.shape[1]]
    return c, dict(center_ori=center_ori, surround_angle=surround_angle, center_r=center_r)


@stimulus({"checkerboard": "rows shifted by a whole tile", "aligned": "rows not shifted"})
def cafe_wall(tile_w=1.0, tile_h=1.0, mortar=0.08, mortar_lum=0.35, shift=0.5, staircase=False,
              n_rows=8, dark=0.0, light=1.0, row_tilt=0.0, size=12.0, ppd=40, control=None):
    """Rows of tiles divided by mortar. shift in tiles between neighbouring rows (0.5 = classic).

    staircase=False: rows shift right, left, right... so neighbouring lines tilt in opposite senses.
    row_tilt (deg) physically tilts mortar lines alternately, for nulling.
    geometry.lines[i].lower_shift: displacement (tiles) of the row below relative to the row above.
    """
    shift = {"checkerboard": 1.0, "aligned": 0.0}.get(control, shift)
    c = Canvas(size, ppd, mortar_lum)
    pitch = tile_h + mortar
    off = [(k if staircase else k % 2) * shift for k in range(int(n_rows))]
    ys = [((n_rows - 1) / 2 - k) * pitch for k in range(int(n_rows))]   # row centres, top first
    sign = [(1 if (staircase or k % 2 == 0) else -1) for k in range(int(n_rows) - 1)]
    slope = np.tan(np.deg2rad(row_tilt))
    H = n_rows * pitch / 2

    def edge(k, X):        # centre of mortar line k (below row k)
        if k < 0:
            return np.full_like(X, H - mortar / 2)
        if k >= n_rows - 1:
            return np.full_like(X, -H + mortar / 2)
        return ys[k] - pitch / 2 + sign[k] * slope * X

    for k in range(int(n_rows)):
        def cov(X, Y, k=k):
            top, bot = edge(k - 1, X) - mortar / 2, edge(k, X) + mortar / 2
            mid, half = (top + bot) / 2, (top - bot) / 2
            u, h = (Y - mid) * ppd, half * ppd
            return np.clip(np.minimum(u + .5, h) - np.maximum(u - .5, -h), 0, 1)

        def lum(X, Y, k=k):
            p = ((X / tile_w - off[k]) % 2.0)
            w = 0.5 / (ppd * tile_w)          # one-pixel linear edge
            tri = np.minimum(np.abs(p - 0.0), np.minimum(np.abs(p - 1.0), np.abs(p - 2.0)))
            v = np.clip(0.5 + tri / (2 * w), 0, 1)
            return np.where(p < 1, light + (dark - light) * v, dark + (light - dark) * v)
        m = abs(slope) * c.w / 2
        c.paint(cov, lum, (-c.w, c.w, ys[k] - pitch / 2 - m, ys[k] + pitch / 2 + m))
    lines = [dict(y=ys[k] - pitch / 2, lower_shift=off[k + 1] - off[k], element_sign=sign[k],
                  tilt=sign[k] * row_tilt, length=c.w) for k in range(int(n_rows) - 1)]
    return c, dict(lines=lines)


@stimulus({"no_element_tilt": "cord elements lie along the circle"})
def fraser_spiral(n_rings=6, r_min=1.2, r_max=5.4, element_angle=15.0, n_elements=36,
                  element_fill=1.25, width_ratio=0.16, pitch=0.0, dark=0.0, light=1.0, bg=0.5,
                  size=12.0, ppd=40, control=None):
    """Concentric CIRCLES made of tilted dark/light cord elements; they look like a spiral.

    pitch (deg): real inward spiral angle added to each ring for nulling (0 = true circles).
    Positive element_angle turns each element inward when travelling counter-clockwise.
    """
    c = Canvas(size, ppd, bg)
    if control == "no_element_tilt":
        element_angle = 0.0
    n = int(n_elements) // 2 * 2
    radii = np.geomspace(r_min, r_max, int(n_rings))
    for r in radii:
        for k in range(n):
            ph = 2 * np.pi * k / n
            f = (ph / (2 * np.pi)) - 0.5
            rr = r * np.exp(-2 * np.pi * f * np.tan(np.deg2rad(pitch)))
            c.rect(rr * np.cos(ph), rr * np.sin(ph), element_fill * 2 * np.pi * rr / n,
                   width_ratio * rr, dark if k % 2 else light,
                   np.rad2deg(ph) + 90 + element_angle + pitch)
    return c, dict(radii=radii, element_angle=element_angle, pitch=pitch)
