"""Frozen analysis of the C0028 convolutional replication (machine 49: pandas, scipy). See PREREG.md, section 6.

  python analysis.py freeze     record the code hash (once, before the commit)
  python analysis.py analyse    refuses until every group is in; writes result.json and result.csv
"""
import json
import sys

import numpy as np
import pandas as pd
from scipy.stats import t as tdist

import experiment as E

MARGIN = 0.032           # 10 % of simultaneous contrast (size 4) in the 16 tuning networks, 0.324
WHITE, SBC, CHECK = E.WHITE, E.SBC, E.CHECK
CONDITIONS = ["none", "a", "b", "light"]
KEY = {"a-b": ("a", "b"), "light-none": ("light", "none")}
SECOND = {"light-b": ("light", "b"), "a-light": ("a", "light"), "a-none": ("a", "none"), "b-none": ("b", "none")}


def interval(x, alpha):
    x = np.asarray(x, float)
    k = tdist.ppf(1 - alpha / 2, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return [float(x.mean()), float(x.mean() - k), float(x.mean() + k)]


def state(x, alpha):
    """zero: (1 - 2 alpha) interval inside +-MARGIN; positive / negative: (1 - alpha) interval excludes 0
    and the effect is not 'zero'; otherwise unclear."""
    _, lo, hi = interval(x, alpha)
    _, l2, h2 = interval(x, 2 * alpha)
    if -MARGIN < l2 and h2 < MARGIN:
        return "zero"
    return "positive" if lo > 0 else "negative" if hi < 0 else "unclear"


def pvalue(x, tail=2):
    x = np.asarray(x, float)
    z = x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))
    return float(2 * tdist.sf(abs(z), len(x) - 1) if tail == 2 else tdist.sf(z, len(x) - 1))


def holm(p):
    p = np.asarray(p, float)
    o = np.argsort(p)
    adj = np.empty(len(p))
    adj[o] = np.minimum(1, np.maximum.accumulate(p[o] * (len(p) - np.arange(len(p)))))
    return adj


def shrink_residual(W1, W0, C1, C0):
    """Per-seed values whose mean is mean(W1) - k mean(W0), k = mean(C1) / mean(C0): what is left of the White
    shift after shrinking by the factor seen in simultaneous contrast. Linearised, so the t interval applies."""
    k = C1.mean() / C0.mean()
    r = W1 - k * W0
    return r.mean() + (r - r.mean()) - W0.mean() / C0.mean() * (C1 - k * C0), float(k)


def decide(ab, ln, shrink):
    """Verdict from the two deciding contrasts and the shrinkage check ('excluded' or 'open')."""
    absent = ("zero", "negative")
    if ab in absent:
        return "architecture-dependent", "a−b が再現しない" + ("。光だけの効果は残る(面のない影の場面に限る)" if ln == "positive" else "")
    if ab == "unclear":
        return "undecided", "a−b が決まらない" + ("。光だけの効果は再現しない" if ln in absent else "")
    if ln == "unclear":
        return "undecided", "a−b は再現したが、光だけの効果が決まらない"
    if ln in absent:
        return "architecture-dependent", "a−b は再現したが、光だけでは動かない。この作りでは手前の面も要る"
    if shrink != "excluded":
        return "undecided", "二つとも再現したが、錯視が一様に縮んだだけという説明を除けない"
    return "replicated", "光が別の帯の経験は、面があってもなくても、ホワイト図形を人の向きへ動かす"


def analyse_table(D):
    """D: seed, condition, figure columns."""
    D = D.copy()
    D["white"], D["sbc"] = D[WHITE].mean(axis=1), D[SBC].mean(axis=1)
    w = {c: D[D.condition == c].set_index("seed").sort_index().drop(columns="condition") for c in CONDITIONS}
    d = {k: w[a].white - w[b].white for k, (a, b) in {**KEY, **SECOND}.items()}
    st = {k: state(d[k], .025 if k in KEY else .05 / len(SECOND)) for k in d}

    left = {}
    for k, (one, two) in KEY.items():
        x, factor = shrink_residual(w[one].white, w[two].white, w[one].sbc, w[two].sbc)
        left[k] = dict(factor=factor, state=state(x, .025), interval=interval(x, .025))
    shrink = "excluded" if all(v["state"] == "positive" for v in left.values()) else "open"
    verdict, why = decide(st["a-b"], st["light-none"], shrink)
    control = {c: interval(w[c].sbc_4, .05) for c in CONDITIONS}
    if not all(v[1] > 0 for v in control.values()):
        verdict, why = "undecided", "陽性対照(同時対比)が出ない条件がある"

    rows = []
    for k, (one, two) in KEY.items():
        # Shrinking, whatever its factor per figure, never carries a figure past both 0 and its old value.
        p = holm([max(pvalue(w[one][f], 1), pvalue(w[one][f] - w[two][f], 1)) for f in WHITE])
        rows += [dict(family="beyond any shrinkage", figure=f, contrast=k, p_holm=q, mean=float((w[one][f] - np.maximum(w[two][f].mean(), 0)).mean()))
                 for f, q in zip(WHITE, p)]
    beyond = {k: [r["figure"] for r in rows if r["contrast"] == k and r["p_holm"] < .05] for k in KEY}
    for fam, cols in (("white", WHITE), ("contrast", SBC), ("checker", CHECK)):
        for k, (one, two) in {**KEY, "light-b": SECOND["light-b"]}.items():
            q = holm([pvalue(w[one][f] - w[two][f]) for f in cols])
            rows += [dict(family=fam, figure=f, contrast=k, p_holm=z, **dict(zip(("mean", "lo95", "hi95"), interval(w[one][f] - w[two][f], .05)))) for f, z in zip(cols, q)]
    for c in CONDITIONS:
        rows += [dict(family="absolute", figure=f, contrast=c, **dict(zip(("mean", "lo95", "hi95"), interval(w[c][f], .05)))) for f in WHITE + SBC + CHECK]

    word = {"positive": "人と同じ向き", "negative": "人と逆の向き", "zero": "ほぼ0", "unclear": "決まらない"}
    absolute = {c: dict(state=state(w[c].white, .05 / 4), interval=interval(w[c].white, .05 / 4)) for c in CONDITIONS}
    for v in absolute.values():
        v["ja"] = word[v["state"]]
    S = dict(n=len(w["a"]), verdict=verdict, reason_ja=why, states=st,
             intervals={k: interval(d[k], .025 if k in KEY else .05 / len(SECOND)) for k in d}, sd={k: float(d[k].std()) for k in d},
             shrinkage=dict(uniform=shrink, left=left, figures_beyond_any_shrinkage=beyond),
             absolute_direction=absolute, positive_control_sbc4=control,
             candidate_falsifier_met=all(interval(d[k], .05)[1] <= 0 for k in ("a-b", "light-b")))
    return S, pd.DataFrame(rows)


def analyse():
    E.check_frozen()
    rows = E.read_quality(E.RUNS)
    use, need = E.wanted(rows)
    if len(E.failed(rows)) > E.MAX_FAILED or not {s for g in need for s in g} <= {r["seed"] for r in rows} or len(use) != len(E.SEEDS):
        sys.exit("not complete, or too many failed seeds: no analysis")
    if {r["code"] for r in rows} != {E.code_hash()}:
        sys.exit("results come from different code versions: no analysis")
    D = pd.concat(map(pd.read_csv, sorted(E.RUNS.glob("illusion_*.csv"))))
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
