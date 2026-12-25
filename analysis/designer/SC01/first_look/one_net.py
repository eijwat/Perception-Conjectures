"""Working check with our own videos and own starting weights. ONLY 'base' and 'grey' are trained here, so the deciding
condition ('over') and the turned backgrounds cannot be seen. Loss and front skill decide the length; the tops only show
whether the published basics appear.   tune.py OUT.csv CHANNELS STEPS LR CLIP HUE|random SEED [SEED ...]"""
import csv
import os
import sys
import time

import core as K
import numpy as np
import torch


CONDS = [c for c in os.environ.get("SC01_CONDS", "base grey").split() if c in ("base", "grey")]


def hue_of(seed):
    return float(np.random.default_rng([6_000_000, seed]).uniform(0, 360))


def main(out, channels, steps, lr, clip, hue, seeds):
    log = csv.writer(open(out, "a", newline=""))
    for s in seeds:
        h = hue_of(s) if hue == "random" else float(hue)
        for cond in CONDS:
            obj, gnd = K.colours(h, cond)
            assert min(obj.min(), gnd.min()) > -1e-3 and max(obj.max(), gnd.max()) < 1 + 1e-3
            net, vid = K.make_net(3_000_000 + s, channels=channels), K.Videos(1_000_000 + s, obj, gnd)
            opt = torch.optim.Adam(net.parameters(), lr=lr, fused=True)
            t0, run = time.time(), []
            for t in range(1, steps + 1):
                run.append(K.train_step(net, opt, vid.batch()[0], clip))
                if t in (100, 200) or t % 200 == 0:
                    err, sk = K.skill(net, K.Videos(2_000_000 + s, obj, gnd))
                    row = []
                    for kind in ("black", "white"):
                        for k, rgb in K.arc_colours(net, kind).items():
                            log.writerow([K.DOT_SD, K.OBJECT_MEAN, K.CHROMA, "-".join(map(str, channels)), lr, clip, s, round(h, 1), cond, t, round(err, 6), round(sk, 4), kind, *k, *np.round(rgb.ravel(), 5)])
                            (c, u), a = K.to_chroma(rgb), np.deg2rad(h)
                            if k[0] in ("ccw", "still_ccw"):
                                row.append("%s%s%s %+.2f(%+.2f)" % (kind[0], "S" if "still" in k[0] else " ", k[1][6], c[0] * np.cos(a) + c[1] * np.sin(a), u[0] * np.cos(a) + u[1] * np.sin(a)))
                    print(f"{s} hue {h:3.0f} {cond} {t:5d} worst {max(run[-100:]):.3f} err {err:.5f} skill {sk:+.2f} {time.time() - t0:4.0f}s |", " ".join(row), flush=True)


if __name__ == "__main__":
    a = sys.argv
    main(a[1], tuple(map(int, a[2].split("-"))), int(a[3]), float(a[4]), float(a[5]), a[6], list(map(int, a[7:])))
