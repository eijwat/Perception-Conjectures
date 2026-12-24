"""Mixed reliabilities (published range), precision of the 10 ms correlation, and noisy covariates."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import numpy as np
from tools.power_corr import analyse, decision_power, draw
H = [.32, .5, .65, .78]
for n in (120, 200, 300):
    for t in ((.5, .1), (.35, .1), (.1, .1)):
        d = decision_power(n, *t, H, H, nsim=400, seed=n)
        print("mixed reliability", n, t, {k: round(float(d[k]), 3) for k in ("sd", "coverage", "adopt", "reject", "point_over_threshold")}, flush=True)
rng = np.random.default_rng(1)
for n in (120, 200):
    for r in ((.35, .5), (.5, .6), (.65, .75)):
        e, _ = analyse(draw(rng, 200, n, 4, .5, .1, *r)); print("n", n, "rel", r, "SD of r(10 ms)", e[:, 0].std().round(3), "SD of r(500 ms)", e[:, 1].std().round(3), flush=True)
# all alignment (0.5) caused by visibility v; v measured with reliability q; what survives partialling?
for q in (.5, .7, .8, .9, .95):
    print("covariate reliability", q, "spurious residual correlation", round(.5 * (1 - q) / (1 - .5 * q), 2))
