"""C0028 replication, convolutional net, machine 55. Plan: PREREG.md. Fixed before any White figure was seen.

  python experiment.py check     throwaway seeds in a temporary folder: time and quality only
  python experiment.py run       all missing groups, one after another; call again to resume
  python experiment.py status    progress and training quality only
  (freeze, before the commit, and the analysis run on machine 49: analysis.py)
Place a file named STOP in this folder to stop after the current group.
"""
import csv
import fcntl
import hashlib
import json
import multiprocessing as mp
import os
import sys
import tempfile
import time
from pathlib import Path

import core as K
import numpy as np

HERE = Path(__file__).resolve().parent
RUNS, FROZEN = HERE / "runs", HERE / "FROZEN.json"
KERNELS, WIDTH, IMAGES, STEPS, BATCH, LR = (3,) * 9, 32, 60000, 24000, 128, 3e-3      # chosen by the rule in tune.py
N_TEST = 4000
GROUP = 10
SEEDS, RESERVE = list(range(1001, 1241)), list(range(1241, 1261))        # 240 + 20; never used before
THROWAWAY = [900011, 900012]
MIN_R2 = 0.90            # lowest of the 16 tuning networks: 0.943
MAX_FAILED = 10
WHITE = [f"white_w{w}_h{h}" for w in (2, 3, 4) for h in (2, 4, 6)]
SBC, CHECK = [f"sbc_{s}" for s in (2, 4, 6)], [f"check_{w}" for w in (2, 3, 4)]
HASHED = [HERE / "core.py", HERE / "experiment.py", HERE / "analysis.py", K.SCENES]


def code_hash():
    h = hashlib.sha256()
    for p in HASHED:
        h.update(p.read_bytes())
    return h.hexdigest()


def check_frozen():
    if not FROZEN.exists() or json.loads(FROZEN.read_text())["code"] != code_hash():
        sys.exit("code differs from FROZEN.json (or is not frozen): stopping")


def figures():
    out = {f"white_w{w}_h{h}": K.O.white_pair(w, h) for w in (2, 3, 4) for h in (2, 4, 6)}
    out.update({f"sbc_{s}": K.O.contrast_pair(s) for s in (2, 4, 6)})
    out.update({f"check_{w}": K.O.checker_pair(w) for w in (2, 3, 4)})
    return out


def groups(seeds):
    return [seeds[i:i + GROUP] for i in range(0, len(seeds), GROUP)]


def read_quality(folder):
    rows = []
    for f in sorted(Path(folder).glob("quality_*.csv")):
        with open(f) as h:
            rows += [dict(r, seed=int(r["seed"]), r2=float(r["r2"])) for r in csv.DictReader(h)]
    return rows


def failed(rows):
    """A seed fails as a whole if any of its four networks is not finite or below MIN_R2."""
    return sorted({r["seed"] for r in rows if not r["r2"] >= MIN_R2})


def wanted(rows):
    """Seeds that make up the sample: the main seeds without failures, topped up from the reserve in order.

    Returns (seeds to use, groups that must exist). Reserve groups are run only when seeds failed."""
    bad, need = set(failed(rows)), groups(SEEDS)
    use = [s for s in SEEDS if s not in bad]
    for g in groups(RESERVE):
        if len(use) >= len(SEEDS):
            break
        need = need + [g]
        use += [s for s in g if s not in bad][:len(SEEDS) - len(use)]
    return use, need


def save(path, rows):
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    tmp.replace(path)


def run_group(seeds, folder, scenes, steps=STEPS):
    """scenes: finished results of K.scene_images, training then test, in seed order."""
    import torch
    t = time.time()
    n = len(seeds)
    X, Y, Xt, Yt = (torch.tensor(np.concatenate([d[j] for d in q])).cuda() for q in (scenes[:n], scenes[n:]) for j in (0, 1))
    p = K.train(seeds, X, Y, KERNELS, WIDTH, steps, BATCH, LR)
    r2 = (1 - ((K.predict(p, Xt, KERNELS) - Yt) ** 2).mean(1) / Yt.var(1)).tolist()
    r2_train = (1 - ((K.predict(p, X[:, :N_TEST], KERNELS) - Y[:, :N_TEST]) ** 2).mean(1) / Y[:, :N_TEST].var(1)).tolist()
    fig = figures()
    v = K.probe(p, KERNELS, fig, "cuda")
    who = [dict(seed=s, condition=c) for s in seeds for c in K.CONDITIONS]
    info = dict(code=code_hash(), torch=torch.__version__, numpy=np.__version__, seconds=round(time.time() - t, 1))
    save(Path(folder) / f"illusion_{seeds[0]}.csv", [dict(w, **dict(zip(fig, map(float, x)))) for w, x in zip(who, v)])
    save(Path(folder) / f"quality_{seeds[0]}.csv",                               # last: it marks completion
         [dict(w, r2=a, train_r2=b, **info) for w, a, b in zip(who, r2, r2_train)])


def scene_jobs(pool, seeds, images=IMAGES):
    return pool.map_async(K.scene_images, [(1_000_000, s, images) for s in seeds] + [(2_000_000, s, N_TEST) for s in seeds], 1)


def run():
    check_frozen()
    RUNS.mkdir(exist_ok=True)
    lock = open(HERE / ".lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        sys.exit("already running")
    (HERE / "PID").write_text(str(os.getpid()))
    with mp.get_context("spawn").Pool(5) as pool:
        while True:
            rows = read_quality(RUNS)
            if len(failed(rows)) > MAX_FAILED:
                sys.exit(f"{len(failed(rows))} seeds failed the training check: stop and report, no analysis")
            todo = [g for g in wanted(rows)[1] if not (RUNS / f"quality_{g[0]}.csv").exists()]
            if not todo:
                break
            job = scene_jobs(pool, todo[0])
            for i, g in enumerate(todo):
                if (HERE / "STOP").exists():
                    return print("STOP found")
                scenes = job.get()
                if i + 1 < len(todo):
                    job = scene_jobs(pool, todo[i + 1])                          # prepared while the GPU works
                run_group(g, RUNS, scenes)
                print(time.strftime("%H:%M:%S"), "group", g[0], "done", flush=True)
    status()


def status():
    rows = read_quality(RUNS)
    use, need = wanted(rows)
    done = {r["seed"] for r in rows}
    print(f"{sum(g[0] in done for g in need)} of {len(need)} groups done; failed the training check: {failed(rows)}")
    for c in K.CONDITIONS:
        q = [r["r2"] for r in rows if r["condition"] == c]
        if q:
            print(f"  {c:6s} R2 min {min(q):.3f} mean {np.mean(q):.3f} max {max(q):.3f}")


def check():
    with tempfile.TemporaryDirectory(dir=HERE) as d, mp.get_context("spawn").Pool(5) as pool:
        t = time.time()
        scenes = scene_jobs(pool, THROWAWAY).get()
        t1 = time.time()
        run_group(THROWAWAY, d, scenes)
        with open(Path(d) / f"illusion_{THROWAWAY[0]}.csv") as f:
            I = list(csv.DictReader(f))
        print("scenes %.0f s, training %.0f s for %d seeds" % (t1 - t, time.time() - t1, len(THROWAWAY)))
        print("R2", [round(r["r2"], 3) for r in read_quality(d)], "| illusion table", len(I), "x", len(I[0]),
              "| all finite", all(np.isfinite(float(r[k])) for r in I for k in figures()))


if __name__ == "__main__":
    {"check": check, "run": run, "status": status}[sys.argv[1]]()
