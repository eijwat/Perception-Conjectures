"""Frozen analysis of SC01 (machine 49: numpy, pandas, scipy). See PREREG.md, section 6.

  python analysis.py freeze     record the code hash (once, before the commit)
  python analysis.py analyse    refuses until every group is in; writes result.json and result.csv
"""
import itertools
import json
import sys

import numpy as np
import pandas as pd
from scipy.stats import t as tdist

import experiment as E

E1, E2 = np.array([2, -1, -1]) / 6 ** .5, np.array([0, 1, -1]) / 2 ** .5
# O = the arc with the squares' colour, T = the other one: fixed from the tuning seeds, grey background only
ARCS = {"black": dict(O="after_half", T="after_ground"), "white": dict(O="after_ground", T="after_half")}
MARGIN = .05                 # one fifth of the squares' colour on arc O in tuning (0.25)
SIDE = {"plus90": 1, "minus90": -1}
MIN_SATURATION = .05         # no hue angle is given for a chroma vector shorter than this


def interval(x, alpha=.05):
    x = np.asarray(x, float)
    k = tdist.ppf(1 - alpha / 2, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return [float(x.mean()), float(x.mean() - k), float(x.mean() + k)]


def state(x, alpha=.05):
    """'0': (1 - 2 alpha) interval inside +-MARGIN; '+' / '-': (1 - alpha) interval excludes 0 and not '0'; else '?'."""
    _, lo, hi = interval(x, alpha)
    _, l2, h2 = interval(x, 2 * alpha)
    if -MARGIN < l2 and h2 < MARGIN:
        return "0"
    return "+" if lo > 0 else "-" if hi < 0 else "?"


def vectors(D, kind, still=True, base=True, raw=False):
    """(seed x condition) tables of the two arcs' chroma in the frame of each seed's hue: {(arc, 'along'|'across')}.

    Averaged over steps and turning directions; minus the still top; minus the grey-on-grey network of the same seed."""
    cols = ["R0", "G0", "B0"] if raw else ["R", "G", "B"]
    D = D[D.kind == kind]
    c, a = D[cols].to_numpy() @ np.stack([E1, E2]).T, np.deg2rad(D.hue.to_numpy())
    D = D[["seed", "condition", "seq", "arc"]].assign(along=c[:, 0] * np.cos(a) + c[:, 1] * np.sin(a), across=c[:, 1] * np.cos(a) - c[:, 0] * np.sin(a))
    D["still"] = D.seq.str.startswith("still")
    m = D.groupby(["still", "arc", "condition", "seed"])[["along", "across"]].mean()
    out = {}
    for name, arc in ARCS[kind].items():
        v = m.loc[False].loc[arc] - (m.loc[True].loc[arc] if still else 0)
        for part in ("along", "across"):
            w = v[part].unstack("condition")
            out[name, part] = w.sub(w["base"], axis=0) if base else w
    return out


def contrasts(V):
    """The six deciding numbers per seed. 'side' = across component, signed towards the background's hue."""
    f = {}
    for a in "OT":
        f[a + " grey"], f[a + " over"] = V[a, "along"]["grey"], V[a, "along"]["over"]
        f[a + " side"] = sum(s * V[a, "across"][c] for c, s in SIDE.items()) / 2
    return f


def decide(s):
    """One verdict for every combination of the six states."""
    o, t = s["O over"], s["T over"]
    if s["O grey"] != "+":
        return "undecided", "土台が出ない: 背景が灰色でも、動くものの弧に動くものの色が出ない"
    if s["O grey"] == s["T grey"] and o == t == "+" and s["T side"] == "0":
        return "none fits", "両方の弧に動くものの色が出るだけ。もう片方に別の色はない"
    if "?" in (o, t):
        return "undecided", "決め手の条件(同じ色相で背景が鮮やか)で、弧の色の向きが決まらない"
    if (o, t) == ("-", "+"):
        if s["T side"] == "+" and s["O side"] == "-" and s["T grey"] == "-":
            return "deviation", "二つの弧の色が入れ替わり、灰色や横向きの背景でも、平均からのずれの向きに従う"
        if "?" in (s["T side"], s["O side"], s["T grey"]):
            return "undecided", "入れ替わりは出たが、灰色か横向きの背景で確かめられない"
        return "none fits", "入れ替わりは出たが、灰色か横向きの背景での値が、ずれの説と合わない"
    if (o, t) == ("+", "-"):
        if s["T grey"] == "-" and s["T side"] == "0":
            return "opponent", "背景の色によらず、もう片方は動くものの反対色"
        if "?" in (s["T grey"], s["T side"]):
            return "undecided", "反対色の向きだが、灰色か横向きの背景で確かめられない"
        return "none fits", "反対色の向きは、背景しだいで変わる"
    if (o, t) == ("+", "+"):
        if s["T side"] == "+":
            if s["T grey"] == "0":
                return "background", "もう片方は背景の平均の色"
            if s["T grey"] == "-":
                return "mixture", "灰色の背景では反対色、色のある背景では背景の色。二つの説の混合"
            if s["T grey"] == "?":
                return "undecided", "背景の色は出るが、灰色の背景での値が決まらない"
            return "none fits", "もう片方の弧に、背景の色と動くものの色が両方出る"
        return ("undecided", "背景の色か動くものの色か、横向きの背景で決まらない") if s["T side"] == "?" else ("none fits", "もう片方の色は、背景の色の向きに従わない")
    if (o, t) == ("+", "0"):
        return "none fits", "もう片方の弧に決まった色が出ない"
    if (o, t) == ("0", "0"):
        return "none fits", "背景に色があると、どちらの弧の色も消える"
    return "none fits", "どの説も予想しない組み合わせ"


def analyse_table(D):
    """D: rows of the arcs_*.csv files."""
    main = contrasts(vectors(D, "black"))
    st = {k: state(v) for k, v in main.items()}
    verdict, why = decide(st)
    still = vectors(D, "black", still=False)
    turning = main["O grey"]
    rest = np.hypot(*[(still["O", p]["grey"] - vectors(D, "black")["O", p]["grey"]).mean() for p in ("along", "across")])
    if rest > turning.mean() / 2:
        verdict, why = "undecided", "土台が出ない: 止まったこまにも、回るこまの半分を超える色が出る"
    rows, alt = [], {}
    for kind, still_, base_, raw in itertools.product(("black", "white"), (True, False), (True, False), (False, True)):
        c = contrasts(vectors(D, kind, still_, base_, raw))
        name = f"{kind}, still {'removed' if still_ else 'kept'}, base {'removed' if base_ else 'kept'}, {'before' if raw else 'after'} the cut"
        alt[name] = decide({k: state(v) for k, v in c.items()})[0]
        rows += [dict(version=name, contrast=k, state=state(v), sd=float(v.std()), **dict(zip(("mean", "lo", "hi"), interval(v)))) for k, v in c.items()]
    # the networks' own tint: chroma of the grey-on-grey networks, in fixed colour axes
    b = D[(D.condition == "base") & (D.kind == "black") & ~D.seq.str.startswith("still")]
    tint = {}
    for name, arc in ARCS["black"].items():
        g = b[b.arc == arc].groupby("seed")[["R", "G", "B"]].mean().to_numpy() @ np.stack([E1, E2]).T
        tint[name] = dict(red=interval(g[:, 0]), green_minus_blue=interval(g[:, 1]))
    angle = {}
    for a in "OT":
        V = vectors(D, "black")
        for c in E.CONDS[1:]:
            v = V[a, "along"][c].mean(), V[a, "across"][c].mean()
            angle[f"{a} {c}"] = dict(size=float(np.hypot(*v)), angle_from_squares=float(np.degrees(np.arctan2(v[1], v[0]))) if np.hypot(*v) >= MIN_SATURATION else None)
    hue = D.groupby("seed").hue.first()
    luma = lambda h: (np.cos(np.deg2rad(h)) * E1[:, None] + np.sin(np.deg2rad(h)) * E2[:, None]).T @ np.array([.299, .587, .114])
    r = {k: float(np.corrcoef(luma(hue.loc[v.index].to_numpy()), v)[0, 1]) for k, v in main.items()}
    return dict(n=len(turning), verdict=verdict, reason_ja=why, states=st, intervals={k: interval(v) for k, v in main.items()}, sd={k: float(v.std()) for k, v in main.items()},
                still_size=float(rest), tint_of_grey_networks=tint, average_vectors=angle, correlation_with_grey_luminance_of_hue=r, verdict_of_other_versions=alt), pd.DataFrame(rows)


def analyse():
    E.check_frozen()
    rows = E.read_quality(E.RUNS)
    use, need = E.wanted(rows)
    if len(E.failed(rows)) > E.MAX_FAILED or not {s for g in need for s in g} <= {r["seed"] for r in rows} or len(use) != len(E.SEEDS):
        sys.exit("not complete, or too many failed seeds: no analysis")
    if {r["code"] for r in rows} != {E.code_hash()}:
        sys.exit("results come from different code versions: no analysis")
    D = pd.concat(map(pd.read_csv, sorted(E.RUNS.glob("arcs_*.csv"))))
    S, T = analyse_table(D[D.seed.isin(use)])
    S["failed_seeds"] = E.failed(rows)
    (E.HERE / "result.json").write_text(json.dumps(S, ensure_ascii=False, indent=1))
    T.to_csv(E.HERE / "result.csv", index=False)
    print(json.dumps(S, ensure_ascii=False, indent=1))


def freeze():
    if E.RUNS.exists():
        sys.exit("runs/ already exists: the code cannot be frozen again")
    E.FROZEN.write_text(json.dumps(dict(code=E.code_hash())))
    print(E.code_hash())


if __name__ == "__main__":
    {"freeze": freeze, "analyse": analyse}[sys.argv[1]]()
