"""SC01 main run, machine 55. Plan: PREREG.md. Written before any network with a coloured background was measured.

  python experiment.py check     throwaway seeds, temporary folder: time and quality only, no colour of any arc
  python experiment.py run       all missing groups; call again to resume. A file named STOP stops after the current group
  python experiment.py status    progress and training quality only
(freeze and analysis run on machine 49: analysis.py)
"""
import csv
import fcntl
import hashlib
import json
import os
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS, FROZEN = HERE / "runs", HERE / "FROZEN.json"
LOOK = ".0265 .33 .50 .30"                       # dots' SD, squares' and background's mean lightness, squares' chroma
os.environ["SC01_LOOK"] = LOOK
CHANNELS, STEPS, BATCH, LR = (3, 24, 48, 96), 800, 8, 1e-3
MEASURE_AT = (500, 600, 700, 800)                # fixed before any top was shown; the average of the four is used
CONDS = ("base", "grey", "over", "plus90", "minus90")
GROUP = 4
SEEDS, RESERVE = list(range(2001, 2057)), list(range(2057, 2065))      # 56 + 8; never used before
THROWAWAY = [910901, 910902, 910903, 910904]
MIN_SKILL = .30
MAX_FAILED = 8
HASHED = [HERE / n for n in ("core.py", "nets.py", "experiment.py", "analysis.py")]
QUALITY = ("seed", "condition", "step", "skill", "error", "code", "torch", "seconds")


def code_hash():
    h = hashlib.sha256()
    for p in HASHED:
        h.update(p.read_bytes())
    return h.hexdigest()


def check_frozen():
    if not FROZEN.exists() or json.loads(FROZEN.read_text())["code"] != code_hash():
        sys.exit("code differs from FROZEN.json (or is not frozen): stopping")


def groups(seeds):
    return [seeds[i:i + GROUP] for i in range(0, len(seeds), GROUP)]


def read_quality(folder):
    rows = []
    for f in sorted(Path(folder).glob("quality_*.csv")):
        with open(f) as h:
            rows += [dict(r, seed=int(r["seed"]), step=int(r["step"]), skill=float(r["skill"])) for r in csv.DictReader(h)]
    return rows


def failed(rows):
    """A seed fails as a whole if any of its five networks ends below MIN_SKILL or not finite."""
    return sorted({r["seed"] for r in rows if r["step"] == STEPS and not r["skill"] >= MIN_SKILL})


def wanted(rows):
    """(seeds to use, groups that must exist): main seeds without failures, topped up from the reserve in order."""
    bad, need = set(failed(rows)), groups(SEEDS)
    use = [s for s in SEEDS if s not in bad]
    for g in groups(RESERVE):
        if len(use) >= len(SEEDS):
            break
        need = need + [g]
        use += [s for s in g if s not in bad][:len(SEEDS) - len(use)]
    return use, need


def save(path, head, rows):
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)
    tmp.replace(path)


def hue_of(seed):
    import numpy as np
    return float(np.random.default_rng([6_000_000, seed]).uniform(0, 360))


def run_group(seeds, folder, steps=STEPS, at=MEASURE_AT):
    import core as K
    import nets as N
    import numpy as np
    import torch
    t0 = time.time()
    hue = [hue_of(s) for s in seeds]
    looks = [[K.colours(h, c) for c in CONDS] for h in hue]
    video, test = (N.ManyVideos([o + s for s in seeds], looks) for o in (1_000_000, 2_000_000))
    net = N.Nets([3_000_000 + s for s in seeds for _ in CONDS], CHANNELS)
    opt = torch.optim.Adam(net.p.values(), lr=LR, fused=True)
    who = [(s, c) for s in seeds for c in CONDS]
    Q, A = [], []
    for t in range(1, steps + 1):
        for g in opt.param_groups:
            g["lr"] = LR * min(1, t / 50) * (.1 if t > .75 * steps else 1)
        N.train_step(net, opt, video.batch(BATCH)[0])
        if t in at:
            err, sk = N.skill(net, test)
            Q += [[s, c, t, float(sk[i]), float(err[i]), code_hash(), torch.__version__, round(time.time() - t0)] for i, (s, c) in enumerate(who)]
            for kind in ("black", "white"):
                for (seq, arc), v in N.arc_colours(net, kind).items():
                    A += [[s, hue[i // len(CONDS)], c, t, kind, seq, arc, *np.round(v[i].ravel(), 6)] for i, (s, c) in enumerate(who)]
    save(Path(folder) / f"arcs_{seeds[0]}.csv", "seed hue condition step kind seq arc R G B R0 G0 B0".split(), A)
    save(Path(folder) / f"quality_{seeds[0]}.csv", QUALITY, Q)                       # last: it marks completion


def run():
    check_frozen()
    RUNS.mkdir(exist_ok=True)
    lock = open(HERE / ".lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        sys.exit("already running")
    (HERE / "PID").write_text(str(os.getpid()))
    while True:
        rows = read_quality(RUNS)
        if len(failed(rows)) > MAX_FAILED:
            sys.exit(f"{len(failed(rows))} seeds failed the training check: stop and report, no analysis")
        todo = [g for g in wanted(rows)[1] if not (RUNS / f"quality_{g[0]}.csv").exists()]
        if not todo:
            return status()
        if (HERE / "STOP").exists():
            return print("STOP found")
        run_group(todo[0], RUNS)
        print(time.strftime("%H:%M:%S"), "group", todo[0][0], "done", flush=True)


def status():
    rows = read_quality(RUNS)
    use, need = wanted(rows)
    done = {r["seed"] for r in rows}
    print(f"{sum(g[0] in done for g in need)} of {len(need)} groups done; failed the training check: {failed(rows)}")
    for c in CONDS:
        q = [r["skill"] for r in rows if r["condition"] == c and r["step"] == STEPS]
        if q:
            print(f"  {c:8s} front skill min {min(q):.2f} mean {sum(q) / len(q):.2f}")


def check():
    with tempfile.TemporaryDirectory(dir=HERE) as d:
        run_group(THROWAWAY, d)
        rows = read_quality(d)
        with open(Path(d) / f"arcs_{THROWAWAY[0]}.csv") as f:
            A = list(csv.reader(f))
        print("seconds", rows[-1]["seconds"], "| arc table", len(A) - 1, "x", len(A[0]), "| all finite", all(abs(float(v)) < 1e6 for r in A[1:] for v in r[7:]))
        for c in CONDS:
            print(" ", c, [round(r["skill"], 2) for r in rows if r["condition"] == c and r["step"] == STEPS])


if __name__ == "__main__":
    {"check": check, "run": run, "status": status}[sys.argv[1]]()
