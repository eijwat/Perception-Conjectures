"""Numbers for RESULT_PREDNET.md, from tune_m30.csv (12 seeds, grey background only) and first_look/replicate.csv."""
import colorsys

import numpy as np
import pandas as pd
from scipy.stats import t as T

from analysis import E1, E2


def ci(x):
    x = np.asarray(x, float); k = T.ppf(.975, len(x) - 1) * x.std(ddof=1) / len(x) ** .5
    return f"{x.mean():+.3f} [{x.mean() - k:+.3f}, {x.mean() + k:+.3f}] sd {x.std(ddof=1):.3f} plus {int((x > 0).sum())}/{len(x)}"


d = pd.read_csv("tune_m30.csv")
d["still"] = d.seq.str.startswith("still")
g = d.groupby(["kind", "arc", "step", "still", "condition", "seed"])[["along", "across"]].mean().along
for kind in ("black", "white"):
    for arc in ("after_half", "after_ground"):
        for step in (200, 600, 1000, 1600):
            v = g[kind, arc, step]
            turn, still = (v[s].unstack("condition") for s in (False, True))
            a = turn.grey; b = turn.grey - turn.base; c = b - (still.grey - still.base)
            print(kind, arc, step, "| as is", ci(a), "| minus base", ci(b), "| minus base, still", ci(c))
print("\nrotation: largest |cw - ccw| of the network means")
w = d[~d.still].pivot_table(index=["kind", "arc", "step", "condition", "seed"], columns="seq", values="along")
print((w.cw - w.ccw).abs().describe()[["mean", "max"]].round(3).to_dict())
print("\nbase networks (grey on grey): chroma vector of each seed, step 1600")
b = d[(d.condition == "base") & (d.step == 1600)]
for (kind, arc, still), q in b.groupby(["kind", "arc", "still"]):
    c = q.groupby("seed")[["R", "G", "B"]].mean().to_numpy() @ np.stack([E1, E2]).T
    print(kind, arc, "still" if still else "turning", "mean size of one network %.3f" % np.hypot(*c.T).mean(), "| size of the average %.3f" % np.hypot(*c.mean(0)), "| red", ci(c[:, 0]), "| green-blue", ci(c[:, 1]))
print("\npublished network, video and start")
r = pd.read_csv("first_look/replicate.csv", header=None, names="seed step loss kind seq arc R G B".split())
for (kind, arc, seq), q in r[r.seq.isin(["ccw", "still_ccw"])].groupby(["kind", "arc", "seq"]):
    print(kind, arc, seq, "  ".join("%d: %.0f deg sat %.0f%%" % (s, colorsys.rgb_to_hsv(*x)[0] * 360, colorsys.rgb_to_hsv(*x)[1] * 100) for s, *x in q[["step", "R", "G", "B"]].itertuples(index=False) if s in (50, 100, 200, 400, 600, 1000, 1500)))
