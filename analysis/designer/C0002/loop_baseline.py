"""How far does the matching loop miss closure for observers with ONE value per place?"""
import itertools, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import numpy as np, pandas as pd
from tools.stimuli import Canvas, to_srgb8
from tools.models.matching_loop import *
OUT = Path(__file__).parent; PPD = 24

def layout(name):
    """base image, three patch masks, local-surround luminances for the anchoring model"""
    P = []
    if name == "one_frame":                       # control: equal surrounds, triangle
        c = Canvas((12, 12), PPD, .35); pts = [(3 * np.cos(a), 3 * np.sin(a)) for a in np.deg2rad([90, 210, 330])]
        s, sur = 1.4, [(.35,)] * 3
    elif name == "separate":                      # three surrounds, 7 deg apart
        c = Canvas((21, 8), PPD, .35); pts = [(-7, 0), (0, 0), (7, 0)]; s = 1.4
        for (x, y), l in zip(pts, (.06, .35, .95)): c.rect(x, y, 5, 5, l)
        sur = [(.06,), (.35,), (.95,)]
    elif name == "adjacent":                      # the same, abutting
        c = Canvas((12, 8), PPD, .35); pts = [(-2, 0), (0, 0), (2, 0)]; s = 1.4
        for (x, y), l in zip(pts, (.06, .35, .95)): c.rect(x, y, 2, 4, l)
        sur = [(.06,), (.35,), (.95,)]
    elif name == "white":                         # White-type: on dark bar, on light bar, on grey field
        c = Canvas((14, 8), PPD, .35)
        for k in range(8): c.rect(-5.5 + k, 0, 1, 6, .06 if k % 2 == 0 else .95)
        pts, s, sur = [(-3.5, 0), (-.5, 0), (4.5, 0)], None, [(.06, .95), (.06, .95), (.35,)]
    elif name == "shadow":                        # checks, right half under a 0.3x shadow
        c = Canvas((12, 9), PPD, .35)
        for i in range(8):
            for j in range(6): c.rect(-5.25 + 1.5 * i, -3.75 + 1.5 * j, 1.5, 1.5, (.9 if (i + j) % 2 else .3) * (.3 if i >= 4 else 1))
        pts, s = [(-2.25, .75), (.75, .75), (3.75, -.75)], 1.5
        sur = [(.9, .3), (.27, .09), (.27, .09)]
    elif name == "no_white":                      # targets are the lightest things in view; A and B share a frame
        c = Canvas((14, 8), PPD, .05); pts = [(-4.5, 0), (-1.5, 0), (4, 0)]; s = 1.4
        c.rect(-3, 0, 6, 4, .06); c.rect(4, 0, 4, 4, .12); sur = [(.06,), (.06,), (.12,)]
    for k, (x, y) in enumerate(pts):
        w, h = (1, 2) if name == "white" else (s, s)
        P.append(c.rect_mask(x, y, w, h).astype(float))
    return c.img, P, sur

LAY = ["one_frame", "separate", "adjacent", "white", "shadow", "no_white"]
starts = list(itertools.product((.15, .25, .4), repeat=3))
rows, pics = [], []
for name in LAY:
    base, P, sur = layout(name)
    pics.append(base * (1 - sum(P)) + .25 * sum(P))
    obs = {f"{k}{'_log' if lg else ''}": FilterObserver(base, P, PPD, k, lg) for k in ("dog", "odog") for lg in (0, 1)}
    obs["anchoring"] = AnchoringObserver(sur, ((0, 1), (0, 1), (2,)) if name == "no_white" else ((0,), (1,), (2,)), (.05,) if name == "no_white" else (.35,))
    for m, o in obs.items():
        for st in starts:
            for d, order in (("ABC", (0, 1, 2)), ("ACB", (0, 2, 1))):
                r, size = loop(o, st, order, 8)
                rows.append(dict(layout=name, model=m, direction=d, start=str(st), size=size, r1=r[0], r2=r[1], r3=r[2], r8=r[7], fixed=abs(cycle_sum(o, st))))
D = pd.DataFrame(rows); D.to_csv(OUT / "loop_baseline.csv", index=False)
def summ(g):
    # normaliser: median size of the largest match offset in this figure; near-zero for one_frame
    s = g["size"].median(); q = 100 / s if s > .01 else np.nan
    p = g.pivot(index="start", columns="direction", values="r1").dropna()
    return pd.Series(dict(no_match=g.r1.isna().mean(), illusion_log10=s, med_abs_r1=g.r1.abs().median(), max_abs_r1=g.r1.abs().max(),
        med_pct=q * g.r1.abs().median(), max_pct=q * g.r1.abs().max(), over5pct=(q * g.r1.abs() > 5).mean(),
        mean_signed_pct=q * g.r1.mean(), sign_flip=((p.ABC * p.ACB < 0) & (p.abs().min(axis=1) > 1e-6)).mean(),
        r2_pct=q * g.r2.abs().median(), r8_max_pct=q * g.r8.abs().max(), fixed_max=g.fixed.max()))
T = D.groupby(["layout", "model"], sort=False).apply(summ, include_groups=False)
T.to_csv(OUT / "loop_summary.csv"); pd.set_option("display.width", 250, "display.max_columns", 30, "display.float_format", lambda v: f"{v:.3g}")
print(T.to_string())
# a relational observer keeps drifting; a one-value observer settles
base, P, sur = layout("separate"); o = FilterObserver(base, P, PPD, "odog", True); r = RelationalObserver(o, .02)
print("relational twist .02, residual per round:", np.round(loop(r, (.25,) * 3, n_loops=8)[0], 4), "reverse", np.round(loop(r, (.25,) * 3, (0, 2, 1), 8)[0], 4))
print("one value,            residual per round:", np.round(loop(o, (.25,) * 3, n_loops=8)[0], 4))
# fixed image, but differences read through a rating or through d' with unequal noise
x = np.linspace(.02, 1, 99)
for pw in (.6, .7, .8, .9):
    f = (x ** pw + (1 - x) ** pw - 1); print(f"compressive rating, exponent {pw}: cycle sum up to {100*f.max():.0f}% of largest difference")
rng = np.random.default_rng(0)
for cv in (.1, .2, .3):
    a = rng.uniform(0, 1, 20000); n = np.exp(rng.normal(0, cv, (20000, 3)))
    print(f"d' with noise differing between pairs, CV {cv}: median |sum| {100*np.median(abs(a/n[:,0]+(1-a)/n[:,1]-1/n[:,2])):.0f}%")
from PIL import Image
H = max(p.shape[0] for p in pics); W = sum(p.shape[1] + 12 for p in pics); im = np.ones((H, W)); x0 = 0
for p in pics: im[:p.shape[0], x0:x0 + p.shape[1]] = p; x0 += p.shape[1] + 12
Image.fromarray(to_srgb8(im)).save(OUT / "layouts.png")
