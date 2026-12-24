"""C0028 network experiment. The plan is PREREG.md; everything here was fixed before any new data.

  python experiment.py check      one throwaway seed: does it run, how long (never shows illusion values)
  python experiment.py freeze     record the code hash (done once, before the plan is committed)
  python experiment.py launch     run all missing seeds in 3 niced processes; call again to resume
  python experiment.py status     progress and training quality only
  python experiment.py analyse    refuses until every seed is in, then writes result.json / result.csv
"""
import argparse, fcntl, hashlib, json, os, subprocess, sys, tempfile, time
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
import numpy as np                                                               # noqa: E402
import pandas as pd                                                              # noqa: E402
from scipy.stats import t as tdist                                               # noqa: E402
from tools.models import occlusion_scenes as O                                   # noqa: E402

RUNS, FROZEN = HERE / "runs", HERE / "FROZEN.json"
CONDITIONS = {"none": "flat", "a": "separate", "b": "shared", "light": "light_only"}
HIDDEN = (4, 32)
SEEDS, RESERVE = list(range(101, 311)), list(range(311, 331))     # 210 + 20; pilot 0-2 never used
THROWAWAY, BLOCKS = 99999, 3
PRIMARY = "white_w2_h4"
MARGIN = 0.04            # smallest difference in predicted reflectance (0..1) that would matter
MIN_R2 = 0.60            # training quality on new scenes; no illusion value is involved
MAX_FAILED = 10
CONTRASTS = {"a-b": ("a", "b"), "a-light": ("a", "light"), "light-none": ("light", "none"), "b-none": ("b", "none"), "a-none": ("a", "none")}
WHITE = [f"white_w{w}_h{h}" for w in (2, 3, 4) for h in (2, 4, 6)]
SBC, CHECK = [f"sbc_{s}" for s in (2, 4, 6)], [f"check_{w}" for w in (2, 3, 4)]


def code_hash():
    h = hashlib.sha256()
    for p in (Path(__file__).resolve(), Path(O.__file__).resolve()):
        h.update(p.read_bytes())
    return h.hexdigest()


def probes(net):
    out = {f"white_w{w}_h{h}": O.white_pair(w, h) for w in (2, 3, 4) for h in (2, 4, 6)}
    out.update({f"sbc_{s}": O.contrast_pair(s) for s in (2, 4, 6)})
    out.update({f"check_{w}": O.checker_pair(w) for w in (2, 3, 4)})
    return {k: O.illusion(net, v) for k, v in out.items()}


def run_seed(seed, out, count=20000, n_test=4000, epochs=60):
    """All conditions and sizes for one seed. Scenes, starting weights and batch order are shared."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    if (out / f"quality_{seed}.csv").exists():
        return False
    t0 = time.process_time()
    train, test = O.make_scenes(1_000_000 + seed, count), O.make_scenes(2_000_000 + seed, n_test)
    Q, I = [], []
    for h in HIDDEN:
        I.append(dict(seed=seed, hidden=h, condition="untrained", **probes(O.Net(h, 3_000_000 + seed))))
    for name, kind in CONDITIONS.items():
        (X, Y), (Xt, Yt) = O.patches(train, kind), O.patches(test, kind)
        for h in HIDDEN:
            net = O.Net(h, 3_000_000 + seed).train(X, Y, epochs=epochs)
            mse = float(np.mean((net.predict(Xt) - Yt) ** 2))
            Q.append(dict(seed=seed, hidden=h, condition=name, r2=1 - mse / float(Yt.var()),
                          train_rmse=float(np.sqrt(np.mean((net.predict(X) - Y) ** 2))), rmse=mse ** .5,
                          code=code_hash(), numpy=np.__version__))
            I.append(dict(seed=seed, hidden=h, condition=name, **probes(net)))
    for q in Q:
        q["cpu_s"] = time.process_time() - t0
    for name, rows in (("illusion", I), ("quality", Q)):          # quality last: it marks completion
        tmp = out / f".{name}_{seed}.tmp"
        pd.DataFrame(rows).to_csv(tmp, index=False)
        tmp.replace(out / f"{name}_{seed}.csv")
    return True


def quality(out):
    f = sorted(Path(out).glob("quality_*.csv"))
    return pd.concat(map(pd.read_csv, f)) if f else pd.DataFrame(columns=["seed", "r2", "code", "cpu_s"])


def failed_seeds(q):
    """A seed fails as a whole if any of its eight networks is not finite or below MIN_R2."""
    bad = ~(q.r2.astype(float) >= MIN_R2)
    return sorted(q.seed[bad].unique())


def needed(q):
    """Main seeds plus one reserve seed, in order, for every failure."""
    want = list(SEEDS)
    bad = set(failed_seeds(q))
    for r in RESERVE:
        if sum(s not in bad for s in want) >= len(SEEDS):
            break
        want.append(r)
    return want, bad


def check_frozen():
    if not FROZEN.exists() or json.loads(FROZEN.read_text())["code"] != code_hash():
        sys.exit("code differs from FROZEN.json (or is not frozen): not running")


def worker(block):
    check_frozen()
    for s in needed(quality(RUNS))[0][block::BLOCKS]:
        if (HERE / "STOP").exists():
            return
        run_seed(s, RUNS)


def launch():
    check_frozen()
    RUNS.mkdir(exist_ok=True)
    lock = open(RUNS / ".lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        sys.exit("already running")
    while True:
        q = quality(RUNS)
        want, bad = needed(q)
        if len(bad) > MAX_FAILED:
            sys.exit(f"{len(bad)} seeds failed the training check: stop and report, no analysis")
        if set(want) <= set(q.seed) or (HERE / "STOP").exists():
            break
        ps = [subprocess.Popen(["nice", "-n", "15", sys.executable, __file__, "worker", "--block", str(k)])
              for k in range(BLOCKS)]
        if any([p.wait() for p in ps]):
            sys.exit("a worker failed; finished seeds are kept, launch again to resume")
    status()


def status():
    q = quality(RUNS)
    want, bad = needed(q)
    done = set(q.seed)
    print(f"{len(done & set(want))} of {len(want)} seeds done; failed the training check: {sorted(bad)}")
    if done:
        print(q.groupby(["hidden", "condition"]).r2.describe()[["min", "mean", "max"]].round(3))
        print(f"mean CPU time per seed {q.groupby('seed').cpu_s.first().mean():.0f} s")


# ------------------------------------------------------------------ analysis
def interval(x, alpha):
    x = np.asarray(x, float)
    m, se = x.mean(), x.std(ddof=1) / np.sqrt(len(x))
    k = tdist.ppf(1 - alpha / 2, len(x) - 1) * se
    return m, m - k, m + k


def state(x, alpha):
    """zero: (1 - 2 alpha) interval inside +-MARGIN; positive / negative: (1 - alpha) interval excludes 0
    and the effect is not 'zero'; otherwise unclear."""
    m, lo, hi = interval(x, alpha)
    _, l2, h2 = interval(x, 2 * alpha)
    if -MARGIN < l2 and h2 < MARGIN:
        return "zero"
    return "positive" if lo > 0 else "negative" if hi < 0 else "unclear"


def decide(s):
    """Verdict for every combination of the five contrast states."""
    p, m, l, b = (s[k] for k in ("a-b", "a-light", "light-none", "b-none"))
    moved = s["a-none"] == "positive"
    null = ("zero", "negative")
    if p == "unclear":
        return "inconclusive", "主な対比(a−b)が決まらない"
    if p == "positive" and not moved:
        return "inconclusive", "a>b だが、a は帯なしより人の向きに動いたと言えない"
    if p == "positive":
        if m == "positive":
            return "occlusion needed", "別の光だけでは足りず、手前の面も要る" + ("(光だけでも一部は動く)" if l == "positive" else "")
        if m in null and l == "positive":
            return "light sufficient", "面がなくても、別の光の帯だけで同じだけ動く"
        return "inconclusive", "a>b は成り立つが、原因が重なりか光かは決まらない"
    if l in null and b in null:
        return "neither", "a>b は成り立たず、光だけ・帯だけでも人の向きに動かない"
    if b == "positive":
        return "neither", "a>b は成り立たない。帯があれば光が同じでも動く(細かい模様の経験で足りる)"
    if l == "positive":
        return "neither", "a>b は成り立たない。光だけの帯は動かすが、面の帯では差が出ない"
    return "neither", "a>b は成り立たない。ほかの対比は決まらない"


def pvalue(x):
    x = np.asarray(x, float)
    return float(2 * tdist.sf(abs(x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))), len(x) - 1))


def holm(p):
    p = np.asarray(p, float)
    o = np.argsort(p)
    adj = np.empty(len(p))
    adj[o] = np.minimum(1, np.maximum.accumulate(p[o] * (len(p) - np.arange(len(p)))))
    return adj


def analyse_table(D):
    """D: seed, hidden, condition, probe columns. Returns (summary dict, table of all contrasts)."""
    M = D.groupby(["seed", "condition"]).mean(numeric_only=True).drop(columns="hidden")   # mean of both sizes
    w = {c: M.xs(c, level="condition").sort_index() for c in [*CONDITIONS, "untrained"]}
    diff = {k: w[a][PRIMARY] - w[b][PRIMARY] for k, (a, b) in CONTRASTS.items()}
    alpha = {k: 0.05 if k == "a-b" else 0.05 / 4 for k in CONTRASTS}
    st = {k: state(v, alpha[k]) for k, v in diff.items()}
    verdict, why = decide(st)
    by_size = {}
    for h in HIDDEN:
        g = D[D.hidden == h].set_index(["seed", "condition"])[PRIMARY].unstack()
        by_size[h] = interval(g.a - g.b, 0.05)
    lo, hi = zip(*[(v[1], v[2]) for v in by_size.values()])
    if max(lo) > 0 and min(hi) < 0:
        verdict, why = "inconclusive", "中間4個と32個で、a−b の向きが逆"
    control = {c: interval(w[c]["sbc_4"], 0.05) for c in CONDITIONS}
    if not all(v[1] > 0 for v in control.values()):
        verdict, why = "inconclusive", "陽性対照(同時対比)が出ない条件がある"
    rows = []
    fam = {"white_variants": [c for c in WHITE if c != PRIMARY], "contrast": SBC, "checker": CHECK}
    for f, cols in fam.items():
        p = holm([pvalue(w["a"][c] - w["b"][c]) for c in cols])
        rows += [dict(family=f, probe=c, contrast="a-b", p_holm=q, **dict(zip(("mean", "lo95", "hi95"), interval(w["a"][c] - w["b"][c], .05))))
                 for c, q in zip(cols, p)]
    conds = [*CONDITIONS, "untrained"]
    p = holm([pvalue(w[c][PRIMARY]) for c in conds])
    rows += [dict(family="absolute", probe=PRIMARY, contrast=c, p_holm=q, **dict(zip(("mean", "lo95", "hi95"), interval(w[c][PRIMARY], .05))))
             for c, q in zip(conds, p)]
    inter = w["a"][PRIMARY] - w["b"][PRIMARY] - w["light"][PRIMARY] + w["none"][PRIMARY]
    rows.append(dict(family="factorial", probe=PRIMARY, contrast="surface x light", p_holm=pvalue(inter), **dict(zip(("mean", "lo95", "hi95"), interval(inter, .05)))))
    for c in conds:                                                     # descriptive, no test
        rows += [dict(family="descriptive", probe=k, contrast=c, p_holm=np.nan, **dict(zip(("mean", "lo95", "hi95"), interval(w[c][k], .05)))) for k in WHITE + SBC + CHECK]
    S = dict(n=len(diff["a-b"]), verdict=verdict, reason_ja=why, states=st,
             intervals={k: interval(v, alpha[k]) for k, v in diff.items()},
             equivalence_intervals={k: interval(v, 2 * alpha[k]) for k, v in diff.items()},
             a_minus_b_by_size=by_size, positive_control_sbc4=control)
    return S, pd.DataFrame(rows)


def analyse():
    check_frozen()
    q = quality(RUNS)
    want, bad = needed(q)
    if len(bad) > MAX_FAILED or not set(want) <= set(q.seed):
        sys.exit("not complete, or too many failed seeds: no analysis")
    if set(q.code) != {code_hash()}:
        sys.exit("results come from different code versions: no analysis")
    use = [s for s in want if s not in bad]
    if len(use) != len(SEEDS):
        sys.exit("not enough valid seeds: no analysis")
    D = pd.concat([pd.read_csv(RUNS / f"illusion_{s}.csv") for s in use])
    S, T = analyse_table(D)
    S["failed_seeds"] = [int(s) for s in sorted(bad)]
    (HERE / "result.json").write_text(json.dumps(S, ensure_ascii=False, indent=1, default=float))
    T.to_csv(HERE / "result.csv", index=False)
    print(json.dumps(S, ensure_ascii=False, indent=1, default=float))


def check():
    """Throwaway seed in a temporary folder; prints shape, quality and time, then deletes everything."""
    with tempfile.TemporaryDirectory() as d:
        t = time.time()
        run_seed(THROWAWAY, d)
        q, i = quality(d), pd.read_csv(Path(d) / f"illusion_{THROWAWAY}.csv")
        print("networks", len(q), "| R2 min", round(q.r2.min(), 3), "| illusion table", i.shape,
              "| all finite", bool(np.isfinite(i.select_dtypes("number")).all().all()),
              f"| CPU {q.cpu_s.iloc[0]:.0f} s, wall {time.time() - t:.0f} s")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("command", choices=["check", "freeze", "launch", "worker", "status", "analyse"])
    a.add_argument("--block", type=int, default=0)
    g = a.parse_args()
    if g.command == "freeze":
        if RUNS.exists():
            sys.exit("runs/ already exists: the code cannot be frozen again")
        FROZEN.write_text(json.dumps(dict(code=code_hash())))
        print(code_hash())
    elif g.command == "worker":
        worker(g.block)
    else:
        globals()[g.command]()
