"""First check: does the published network, trained on the published red-square video, give the published basics?
Usage: replicate.py STEPS SEED [SEED ...]      seed -1 = the published starting weights (0.pth). Red squares on grey only."""
import csv
import sys
import time

import core as K
import numpy as np
import torch

BATCH, T = 20, 20


def clip(video, step):
    """Published order: 20 consecutive stretches of 20 frames, each with the frame that follows; wraps at the end."""
    n = (len(video) - 1) // T
    i = [(step * BATCH + b) % n * T for b in range(BATCH)]
    return torch.tensor(np.stack([video[j:j + T + 1] for j in i]), device="cuda").permute(0, 1, 4, 2, 3).float() / 255


def main(steps, seeds):
    video = np.memmap(K.PRIVATE / "red.rgb", "u1", "r").reshape(-1, K.H, K.W, 3)
    log = csv.writer(open("replicate.csv", "a", newline=""))
    for s in seeds:
        net = K.make_net(None if s < 0 else s, K.PRIVATE / "0.pth" if s < 0 else None)
        opt = torch.optim.Adam(net.parameters(), lr=1e-3)
        t0 = time.time()
        for t in range(1, steps + 1):
            loss = K.train_step(net, opt, clip(video, t - 1))
            if t in (25, 50, 100, 150) or t % 100 == 0:
                print(f"seed {s} step {t} frames {t * 400} loss {loss:.4f} {time.time() - t0:.0f} s {torch.cuda.max_memory_allocated() / 1e9:.1f} GB")
                for kind in ("black", "white"):
                    v = K.arc_colours(net, kind)
                    for k, rgb in v.items():
                        log.writerow([s, t, round(loss, 5), kind, *k, *np.round(rgb, 5)])
                    c = {k: K.to_chroma(q) for k, q in v.items()}
                    print("   ", kind, " | ".join(f"{r} {a[6:]:6s} size {np.hypot(*c[r, a]):.3f} angle {np.degrees(np.arctan2(*c[r, a][::-1])) % 360:3.0f}"
                          for r in ("ccw", "cw", "still_ccw") for a in ("after_ground", "after_half")), flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), list(map(int, sys.argv[2:])))
