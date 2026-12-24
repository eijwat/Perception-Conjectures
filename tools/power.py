"""Sample-size simulation for within-subject 2AFC (method of constant stimuli) and adjustment tasks.

Every subject has a true contrast value  effect + N(0, sd_between). Measurement noise comes from
trials: settings with SD `sd_trial`, or binary responses from a cumulative Gaussian (`jnd` = its SD)
whose PSE is fitted by maximum likelihood, exactly as the real data would be.

Designs (all tested on one contrast per subject):
  paired       A - B
  interaction  (A1 - A2) - (B1 - B2): conjecture predicts `effect`, rival predicts 0
  equivalence  two one-sided tests that |A - B| < margin (for conjectures that predict NO difference)
  correlation  Pearson r between two illusion strengths across subjects (`effect` = true r)

CLI:  python tools/power.py --design interaction --effect 0.3 --sd 0.4 --task 2afc --jnd 0.5 --trials 80
Units of effect, sd, jnd, sd_trial, margin must agree (e.g. % length or deg).
"""
import argparse

import numpy as np
from scipy.stats import norm, t as tdist

CELLS = {"paired": [1, -1], "equivalence": [1, -1], "interaction": [1, -1, -1, 1]}


def fit_pse(k, n, levels, lapse=0.02, n_mu=61, sigmas=None, span=None):
    """ML PSE for each row of k (successes per level, n trials each). Slope is fitted too."""
    levels = np.asarray(levels, float)
    span = span or np.abs(levels).max()
    mu = np.linspace(-1.3 * span, 1.3 * span, n_mu)
    sigmas = span * np.geomspace(0.08, 1.6, 12) if sigmas is None else np.asarray(sigmas)
    M, S = np.meshgrid(mu, sigmas, indexing="ij")
    p = lapse / 2 + (1 - lapse) * norm.cdf((levels - M[..., None]) / S[..., None])
    p = np.clip(p.reshape(-1, len(levels)), 1e-9, 1 - 1e-9)
    lp, lq = np.log(p), np.log1p(-p)
    out = np.empty(len(k))
    for i in range(0, len(k), 4000):
        kk = k[i:i + 4000]
        prof = (kk @ (lp - lq).T + n * lq.sum(1)).reshape(len(kk), n_mu, -1).max(2)
        j = np.clip(prof.argmax(1), 1, n_mu - 2)
        r = np.arange(len(kk))
        a, b, c = prof[r, j - 1], prof[r, j], prof[r, j + 1]
        den = a - 2 * b + c
        d = np.where(den < 0, 0.5 * (a - c) / np.where(den < 0, den, -1), 0)
        out[i:i + 4000] = mu[j] + np.clip(d, -1, 1) * (mu[1] - mu[0])
    return out


def _measure(true, rng, task, trials, sd_trial, jnd, n_levels, level_span, lapse):
    """Noisy estimate of each true value."""
    if task == "adjustment":
        return true + rng.normal(0, sd_trial / np.sqrt(trials), true.shape)
    lev = np.linspace(-1, 1, n_levels) * level_span
    n = max(1, int(round(trials / n_levels)))
    p = lapse / 2 + (1 - lapse) * norm.cdf((lev - true[..., None]) / jnd)
    k = rng.binomial(n, p)
    return fit_pse(k.reshape(-1, n_levels), n, lev, lapse).reshape(true.shape)


def power(n, effect, sd_between, design="paired", task="adjustment", trials=20, sd_trial=1.0, jnd=1.0,
          sd_bias=0.0, n_levels=7, level_span=None, lapse=0.02, margin=None, alpha=0.05, two_sided=True,
          nsim=2000, seed=0):
    """Return (power, 95 % half-width of the Monte-Carlo error).

    trials = trials per subject and CONDITION. sd_between = SD across people of the tested contrast
    (for 'correlation': SD of each illusion's strength). sd_bias = SD of each person's overall bias.
    level_span defaults to 2.5 jnd plus room for the effect and for differences between people.
    """
    rng = np.random.default_rng(seed)
    if design == "correlation":
        if not -1 < effect < 1:
            raise ValueError("for design='correlation', effect is a correlation")
        z = rng.normal(size=(2, nsim, n))
        z[1] = effect * z[0] + np.sqrt(1 - effect ** 2) * z[1]
        true, big = np.moveaxis(z, 0, -1) * sd_between, 0.0
    else:
        w = np.array(CELLS[design], float)
        c = effect + rng.normal(0, sd_between, (nsim, n))
        true, big = c[..., None] * w / (w @ w), abs(effect) / len(w)
    true = true + rng.normal(0, sd_bias, (nsim, n, 1)) if sd_bias else true
    if level_span is None:
        level_span = 2.5 * jnd + big + 2 * np.hypot(sd_between / 2, sd_bias)
    est = _measure(true, rng, task, trials, sd_trial, jnd, n_levels, level_span, lapse)
    q = 1 - (alpha / 2 if two_sided and design != "equivalence" else alpha)
    if design == "correlation":
        a, b = (est - est.mean(1, keepdims=True)).transpose(2, 0, 1)
        r = (a * b).sum(1) / np.sqrt((a ** 2).sum(1) * (b ** 2).sum(1))
        T = r * np.sqrt((n - 2) / (1 - r ** 2)) * (np.sign(effect) or 1)
        hit = T > tdist.ppf(q, n - 2)
        if effect == 0 and two_sided:
            hit = np.abs(T) > tdist.ppf(q, n - 2)
    else:
        d = est @ w
        se = d.std(1, ddof=1) / np.sqrt(n)
        crit = tdist.ppf(q, n - 1)
        if design == "equivalence":
            if not margin:
                raise ValueError("design='equivalence' needs margin")
            hit = ((d.mean(1) + margin) / se > crit) & ((d.mean(1) - margin) / se < -crit)
        else:
            T = d.mean(1) / se * (np.sign(effect) or 1)
            hit = np.abs(T) > crit if effect == 0 and two_sided else T > crit
    p = hit.mean()
    return float(p), float(1.96 * np.sqrt(max(p * (1 - p), 1 / nsim) / nsim))


def find_n(target=0.9, n_min=6, n_max=400, **kw):
    """Smallest n whose simulated power reaches `target` (None if n_max is not enough)."""
    lo, hi = n_min - 1, n_min
    while power(hi, **kw)[0] < target:
        lo, hi = hi, hi * 2
        if lo >= n_max:
            return None
    hi = min(hi, n_max)
    if power(hi, **kw)[0] < target:
        return None
    while hi - lo > 1:
        m = (lo + hi) // 2
        lo, hi = (lo, m) if power(m, **kw)[0] >= target else (m, hi)
    return hi


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--design", default="paired", choices=[*CELLS, "correlation"])
    a.add_argument("--task", default="adjustment", choices=["adjustment", "2afc"])
    for f, d in (("effect", None), ("sd", None), ("sd-trial", 1.0), ("jnd", 1.0), ("margin", None),
                 ("sd-bias", 0.0), ("alpha", 0.05), ("target", 0.9)):
        a.add_argument("--" + f, type=float, default=d, required=f in ("effect", "sd"))
    a.add_argument("--trials", type=int, default=20)
    a.add_argument("--n", type=int, help="report power for this n instead of searching")
    a.add_argument("--nsim", type=int, default=2000)
    g = a.parse_args()
    kw = dict(effect=g.effect, sd_between=g.sd, design=g.design, task=g.task, trials=g.trials,
              sd_trial=g.sd_trial, jnd=g.jnd, margin=g.margin, sd_bias=g.sd_bias, alpha=g.alpha, nsim=g.nsim)
    n = g.n or find_n(g.target, **kw)
    if n is None:
        print("more than 400 subjects needed")
    else:
        p, e = power(n, **{**kw, "seed": 1})
        print(f"n = {n}: power = {p:.3f} +- {e:.3f} (fresh simulation)")


if __name__ == "__main__":
    main()
