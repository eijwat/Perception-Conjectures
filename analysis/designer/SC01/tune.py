"""Working check, many seeds. ONLY 'base' and 'grey' are trained here: the deciding condition 'over' and the turned
backgrounds are never built, so they cannot be seen.     tune.py OUT.csv STEPS EVERY BATCH LR HUE|random SEED..."""
import csv
import sys
import time

import core as K
import nets as N
import numpy as np
import torch

CHANNELS, CONDS = (3, 24, 48, 96), ("base", "grey")


def hue_of(seed):
    return float(np.random.default_rng([6_000_000, seed]).uniform(0, 360))


def measure(net, hue, conds):
    """rows: per network and top: chroma along and across the squares' hue, cut and before the cut."""
    rows = []
    a = np.deg2rad(np.repeat(hue, len(conds)))
    for kind in ("black", "white"):
        for (seq, arc), v in N.arc_colours(net, kind).items():
            c = K.to_chroma(v)                                                            # (networks, 2, 2)
            along, across = c[..., 0] * np.cos(a)[:, None] + c[..., 1] * np.sin(a)[:, None], c[..., 1] * np.cos(a)[:, None] - c[..., 0] * np.sin(a)[:, None]
            for i in range(net.M):
                rows.append([i // len(conds), conds[i % len(conds)], kind, seq, arc, *np.round([along[i, 0], across[i, 0], along[i, 1], across[i, 1]], 5), *np.round(v[i].ravel(), 4)])
    return rows


def main(out, steps, every, B, lr, hue, seeds):
    hue = np.array([hue_of(s) if hue == "random" else float(hue) for s in seeds])
    looks = [[K.colours(h, c) for c in CONDS] for h in hue]
    vid, test = (N.ManyVideos([o + s for s in seeds], looks) for o in (1_000_000, 2_000_000))
    net = N.Nets([3_000_000 + s for s in seeds for _ in CONDS], CHANNELS)
    opt = torch.optim.Adam(net.p.values(), lr=lr, fused=True)
    log = csv.writer(open(out, "w", newline=""))
    log.writerow("step seed hue condition kind seq arc along across along_raw across_raw R G B R0 G0 B0 skill err".split())
    t0, worst = time.time(), 0
    for t in range(1, steps + 1):
        for g in opt.param_groups:
            g["lr"] = lr * min(1, t / 50) * (.1 if t > .75 * steps else 1)
        worst = max(worst, N.train_step(net, opt, vid.batch(B)[0]).max().item() if t > 100 else 0)
        if t % every == 0:
            err, sk = N.skill(net, test)
            rows = measure(net, hue, CONDS)
            for r in rows:
                i = r[0] * len(CONDS) + CONDS.index(r[1])
                log.writerow([t, seeds[r[0]], round(hue[r[0]], 1), *r[1:], round(float(sk[i]), 4), round(float(err[i]), 6)])
            print(f"\nstep {t} {time.time() - t0:.0f} s worst loss {worst:.3f} error {err.mean():.5f} skill " + " ".join(f"{c} {sk[i::len(CONDS)].mean():.2f} (min {sk[i::len(CONDS)].min():.2f})" for i, c in enumerate(CONDS)))
            for kind in ("black", "white"):
                for seq in ("ccw", "cw", "still_ccw"):
                    line = []
                    for arc in ("after_ground", "after_half"):
                        v = {c: np.array([r[5:9] for r in rows if r[1:5] == [c, kind, seq, arc]], float) for c in CONDS}
                        d = v["grey"] - v["base"]
                        line.append(f"{arc}: along {d[:, 0].mean():+.3f} sd {d[:, 0].std(ddof=1):.3f} raw {d[:, 2].mean():+.3f} sd {d[:, 2].std(ddof=1):.3f} across {d[:, 1].mean():+.3f}")
                    print(f"  {kind} {seq:9s} " + " | ".join(line), flush=True)
            worst = 0


if __name__ == "__main__":
    a = sys.argv
    main(a[1], int(a[2]), int(a[3]), int(a[4]), float(a[5]), a[6], list(map(int, a[7:])))
