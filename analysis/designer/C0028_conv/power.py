"""Number of seeds and expected verdicts, from made-up numbers only. Writes power.txt."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis as A                                                             # noqa: E402


def fake(rng, white, sd, n=240, sbc=(.32, .32, .32, .32), sd_sbc=.05):
    """white: mean White effect for none, a, b, light. sd: SD over seeds of any difference of two conditions."""
    rows = []
    shared = rng.normal(0, .1, n)
    cs = rng.normal(0, sd_sbc, n)
    for c, m, s in zip(A.CONDITIONS, white, sbc):
        base = m + shared + rng.normal(0, sd / 2 ** .5, n)
        q = {f: base + rng.normal(0, .03, n) for f in A.WHITE}
        q.update({f: s + cs + rng.normal(0, .02, n) for f in A.SBC})
        q.update({f: rng.normal(0, .1, n) for f in A.CHECK})
        rows.append(pd.DataFrame(dict(seed=np.arange(n), condition=c, **q)))
    return pd.concat(rows)


def main():
    rng = np.random.default_rng(1)
    print(f"One deciding contrast, margin {A.MARGIN}: % 'positive' at true effect 0.032 / 0.05 / 0.07, and % 'zero' at 0")
    for sd in (.03, .089, .125, .175, .25):
        for n in (120, 160, 240, 320):
            r = []
            for eff, want in ((.032, "positive"), (.05, "positive"), (.07, "positive"), (0, "zero")):
                r.append(np.mean([A.state(rng.normal(eff, sd, n), .025) == want for _ in range(1500)]))
            print(f"  SD {sd:.3f}  n {n:3d}  " + "  ".join(f"{100 * v:4.0f}" for v in r))
    print("\nWhole plan, n = 240: % of each verdict (100 simulated experiments per line)")
    S = [("nothing moves", (-.12, -.12, -.12, -.12), (.32,) * 4),
         ("both effects 0.05", (-.12, -.07, -.12, -.07), (.32,) * 4),
         ("both effects 0.07 (same share of contrast as experiment 1)", (-.12, -.05, -.12, -.05), (.32,) * 4),
         ("only with a surface, 0.07", (-.12, -.05, -.12, -.12), (.32,) * 4),
         ("only without a surface, 0.07", (-.12, -.12, -.12, -.05), (.32,) * 4),
         ("pure shrinkage by 40 %, White -0.12", (-.12, -.072, -.12, -.072), (.32, .192, .32, .192)),
         ("opposite direction, -0.07", (-.05, -.12, -.05, -.12), (.32,) * 4)]
    for sd in (.089, .125, .175):
        print(f" SD {sd}")
        for name, w, s in S:
            v = [A.analyse_table(fake(rng, w, sd, sbc=s))[0]["verdict"] for _ in range(100)]
            print(f"  {name:62s}" + "  ".join(f"{k} {100 * v.count(k) / len(v):.0f}" for k in ("replicated", "architecture-dependent", "undecided")), flush=True)


if __name__ == "__main__":
    main()
