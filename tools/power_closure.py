"""Power of the closure test (C0002): in one frozen picture A = B and B = C hold; does C = A?

Every pair is judged by forced choice in the SAME frozen picture. z = probit of the choice rate, and
S = z(A over B) + z(B over C) + z(C over A). If every place has one value, S has mean 0 even when the
50/50 calibration was a little off; the plain C-versus-A rate then keeps the calibration error.
A pair-specific offset ('twist', in probit units, mean mu, spread sd_between) adds to S.
"""
import numpy as np
from scipy.stats import norm, t as tdist

MARGIN = float(norm.ppf(0.55))            # 45-55 % choices, the bound named in the candidate


def simulate(rng, nsim, n, trials, mu, sd_between=0.2, calibration=0.25, pair_noise_cv=0.2, lapse=0.02):
    """Per-person (S, z of C over A), each (nsim, n)."""
    e = rng.normal(0, calibration, (nsim, n, 2))
    twist = rng.normal(mu, sd_between, (nsim, n))
    d = np.stack([e[..., 0], e[..., 1], twist - e.sum(-1)], -1) / np.exp(rng.normal(0, pair_noise_cv, (nsim, n, 3)))
    p = lapse / 2 + (1 - lapse) * norm.cdf(d)
    k = rng.binomial(trials, p)
    z = norm.ppf((k + 0.5) / (trials + 1))
    return z.sum(-1), z[..., 2]


def interval(x, alpha):
    n = x.shape[-1]
    m, h = x.mean(-1), tdist.ppf(1 - alpha / 2, n - 1) * x.std(-1, ddof=1) / np.sqrt(n)
    return m - h, m + h


def closure_power(n, trials, mu, nsim=2000, seed=0, alpha=0.05, use="S", **kw):
    """One figure. absent: 95 % interval inside +-MARGIN; present: interval excludes 0 and is not absent."""
    S, ca = simulate(np.random.default_rng(seed), nsim, n, trials, mu, **kw)
    lo, hi = interval(S if use == "S" else ca, alpha)
    absent = (lo > -MARGIN) & (hi < MARGIN)
    return dict(absent=absent.mean(), present=(((lo > 0) | (hi < 0)) & ~absent).mean(),
                excludes_zero=((lo > 0) | (hi < 0)).mean(), sd=(S if use == "S" else ca).std())


def claim_power(n, trials, mus, control=0.0, nsim=2000, seed=0, **kw):
    """Whole claim. Rejected: all figures 'absent'. Supported: at least one figure whose S differs from 0
    AND from its single-frame control, both at the Bonferroni level alpha / number of figures."""
    rng = np.random.default_rng(seed)
    a = 0.05 / len(mus)
    absent, ok = np.ones(nsim, bool), np.zeros(nsim, bool)
    for m in mus:
        S, C = (simulate(rng, nsim, n, trials, v, **kw)[0] for v in (m, control))
        lo, hi = interval(S, .05)
        inside = (lo > -MARGIN) & (hi < MARGIN)
        absent &= inside
        (l1, h1), (l2, h2) = interval(S, a), interval(S - C, a)
        ok |= (((l1 > 0) & (l2 > 0)) | ((h1 < 0) & (h2 < 0))) & ~inside
    return dict(rejected=absent.mean(), supported=ok.mean(), undecided=1 - absent.mean() - ok.mean())
