"""Expected verdicts from made-up numbers whose spread comes from the tuning seeds (grey background only). Writes to stdout."""
import sys

import numpy as np
import pandas as pd

import analysis as A

KEYS = ("O grey", "O over", "O side", "T grey", "T over", "T side")
G = .67                    # |background - squares| in 'over', in units of the squares' chroma


def worlds(o, t):
    """Means of the six numbers; o, t = size of the colour on the two arcs on grey."""
    return {"opponent": (o, o, 0, -t, -t, 0), "background": (o, o, 0, 0, t * 5 / 3, t),
            "deviation": (o, -G * o, -o, -t, G * t, t), "mixture": (o, o, 0, -t, G * t, t),
            "squares' colour on both arcs": (o, o, 0, t, t, 0), "no colour on T": (o, o, 0, 0, 0, 0)}


def main(sd_o, sd_t, n=56, runs=2000):
    rng = np.random.default_rng(1)
    print(f"n = {n}, SD of arc O {sd_o}, of arc T {sd_t} ('side' averages two networks: SD x 0.85)")
    for t in (.06, .10, .15, .25):
        print(f" colour of arc T {t} (arc O 0.25)")
        for name, m in worlds(.25, t).items():
            sd = np.array([sd_o, sd_o, .85 * sd_o, sd_t, sd_t, .85 * sd_t])
            v = [A.decide(dict(zip(KEYS, (A.state(c) for c in rng.normal(m, sd, (n, 6)).T))))[0] for _ in range(runs)]
            print(f"   {name:30s}" + "  ".join(f"{k} {100 * v.count(k) / runs:.0f}" for k in ("opponent", "background", "deviation", "mixture", "none fits", "undecided")))


if __name__ == "__main__":
    main(*map(float, sys.argv[1:3]))
