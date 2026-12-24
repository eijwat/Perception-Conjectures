"""Example stimuli and trial timeline for C0027 (nominal sRGB; not calibrated)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from tools.stimuli import disk_in_surround, equiluminant, noise_mask, tilt_illusion, to_srgb8
OUT = Path(__file__).parent; G = (.5, .5, .5); Y, O = -90, -45      # yellow target, orange inducer
T = dict(lightness=dict(target=G, inducer=(1., 1., 1.)),
         hue=dict(target=equiluminant(Y, .5, .5), inducer=equiluminant(O, .5, .5)),
         saturation=dict(target=equiluminant(0, .2, .5), inducer=equiluminant(0, .6, .5)))
def get(name, control=False, noise=0.):
    if name == "tilt":
        return tilt_illusion(center_ori=90, surround_angle=15, sf=2, center_r=1, surround_r=4, gap=.05, size=10, noise_rms=noise, control="no_surround" if control else None)
    return disk_in_surround(**T[name], noise_rms=noise, control="neutral_surround" if control else None)
names = ["lightness", "saturation", "hue", "tilt"]
cols = ["inducer", "neutral surround", "inducer + noise (visibility match)", "mask (separate block)"]
fig, ax = plt.subplots(4, 4, figsize=(11, 11))
for i, n in enumerate(names):
    ims = [get(n), get(n, True), get(n, noise=.12), noise_mask(colour=n in ("hue", "saturation"), contrast=.9)]
    for j, s in enumerate(ims):
        ax[i, j].imshow(to_srgb8(s.image), cmap="gray", vmin=0, vmax=255); ax[i, j].set_xticks([]); ax[i, j].set_yticks([])
        if i == 0: ax[i, j].set_title(cols[j], fontsize=10)
        if j == 0: ax[i, j].set_ylabel(n, fontsize=11)
        if j < 3: s.save(OUT / f"{n}_{['inducer', 'neutral', 'noise'][j]}.png")
fig.tight_layout(); fig.savefig(OUT / "stimuli.png", dpi=80)
fig, ax = plt.subplots(figsize=(11, 3.6))
for k, (lab, st, m) in enumerate([("A  10 ms, no mask (main)", 10, 0), ("B  500 ms, no mask (main)", 500, 0), ("C  500 ms + noise (visibility match)", 500, 0), ("D  10 ms + mask (secondary)", 10, 1), ("E  500 ms + mask (secondary)", 500, 1)]):
    x = 0
    for d, c, tx in [(600, "#dddddd", "fixation 600"), (st, "#d95f02", f"{st}")] + ([(200, "#7570b3", "mask 200")] if m else []) + [(1000 - 200 * m, "#f2f2f2", "blank grey, response")]:
        ax.add_patch(Rectangle((x, -k - .35), d, .7, fc=c, ec="k", lw=.5))
        if d > 100: ax.text(x + d / 2, -k, tx, ha="center", va="center", fontsize=8)
        x += d
    ax.text(-15, -k, lab, ha="right", va="center", fontsize=9)
ax.set_xlim(-650, 2150); ax.set_ylim(-4.6, .6); ax.set_yticks([]); ax.set_xticks(range(0, 2101, 300)); ax.set_xlabel("time in trial (ms)")
for s in ("left", "right", "top"): ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(OUT / "timeline.png", dpi=90)
for n in T:
    for k, v in T[n].items(): print(n, k, np.round(v, 3), "Y", round(float(np.dot(v, [.2126, .7152, .0722])), 3))
