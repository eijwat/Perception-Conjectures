"""Choice of network and training length. ONLY training quality (R2 on new scenes) and simultaneous
contrast are computed here; no White or checkerboard figure is built, so none can be seen.

Rule, written before the first run: among settings whose contrast effect (size 4) is above 0 in every
network, take the highest R2 averaged over the 4 conditions and the tuning seeds; within 0.005 of the
best, take the cheapest. Tuning seeds 900001-900004 are used nowhere else.
GRID ran first (tuning.csv). The deeper net and the higher rate had each won, so MORE combines them
(tuning_more.csv); the same rule picks from both files, and no further round is allowed.
"""
import csv
import multiprocessing as mp
import sys
import time

import core as K
import numpy as np
import torch

SEEDS = [900001, 900002, 900003, 900004]
FIVE, NINE = (5, 5, 5, 5, 3), (3,) * 9
#          layers width images steps  lr
GRID = [(FIVE, 32, 20000, 4000, 1e-3), (FIVE, 32, 20000, 4000, 3e-3), (NINE, 32, 20000, 4000, 1e-3),
        (FIVE, 32, 20000, 12000, 1e-3), (FIVE, 32, 60000, 12000, 1e-3), (NINE, 32, 60000, 12000, 1e-3),
        (FIVE, 64, 60000, 12000, 1e-3), (FIVE, 32, 60000, 12000, 3e-3), (FIVE, 32, 60000, 24000, 1e-3)]

MORE = [(NINE, 32, 60000, 12000, 3e-3), (NINE, 32, 60000, 24000, 3e-3), (NINE, 64, 60000, 12000, 3e-3)]


def main(path, grid):
    with mp.get_context("spawn").Pool(6) as pool:
        tr = pool.map(K.scene_images, [(1_000_000, s, 60000) for s in SEEDS], 1)
        te = pool.map(K.scene_images, [(2_000_000, s, 4000) for s in SEEDS], 1)
    X, Y, Xt, Yt = (torch.tensor(np.concatenate([d[j] for d in q])).cuda() for q in (tr, te) for j in (0, 1))
    pair = {"sbc_4": K.O.contrast_pair(4)}
    with open(path, "w", newline="") as f:
        out = csv.writer(f)
        out.writerow("kernels width images steps lr seed condition r2 train_r2 sbc_4 seconds".split())
        for ker, w, n, steps, lr in grid:
            t = time.time()
            p = K.train(SEEDS, X[:, :n], Y[:, :n], ker, w, steps, 128, lr)
            sec = time.time() - t
            r2 = 1 - ((K.predict(p, Xt, ker) - Yt) ** 2).mean(1) / Yt.var(1)
            r1 = 1 - ((K.predict(p, X[:, :4000], ker) - Y[:, :4000]) ** 2).mean(1) / Y[:, :4000].var(1)
            sbc = K.probe(p, ker, pair, "cuda")[:, 0]
            for i in range(len(r2)):
                out.writerow(["-".join(map(str, ker)), w, n, steps, lr, SEEDS[i // 4], list(K.CONDITIONS)[i % 4],
                              round(r2[i].item(), 4), round(r1[i].item(), 4), round(float(sbc[i]), 4), round(sec, 1)])
            f.flush()
            q = r2.reshape(-1, 4).mean(0).tolist()
            print(ker, w, n, steps, lr, "R2 by condition", np.round(q, 3), "mean %.4f min %.3f" % (np.mean(q), r2.min()),
                  "train %.3f" % r1.mean(), "sbc_4 mean %.3f min %.3f" % (sbc.mean(), sbc.min()), "%.0f s" % sec, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], MORE if "more" in sys.argv[1] else GRID)
