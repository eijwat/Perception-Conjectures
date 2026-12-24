"""Power for a DIFFERENCE between two mean between-task correlations, corrected for unreliability.

Model: every person has a true strength for each of k tasks in each of two conditions (e.g. 10 ms and
500 ms). It is measured in two sessions. Between-task correlations are taken ACROSS sessions only
(task i on day 1 with task j on day 2), so that a good or bad day cannot create a correlation, and are
divided by the pooled test-retest reliability. Confidence intervals come from a jackknife over people.
"""
import numpy as np
from scipy.stats import norm


def true_cov(k, rho1, rho2, same):
    """Covariance of the 2k true scores. same = correlation of one task between the conditions."""
    a, b = (np.full((k, k), r) for r in (rho1, rho2))
    c = np.full((k, k), same * np.sqrt(max(rho1, 0) * max(rho2, 0)))
    for m, d in ((a, 1), (b, 1), (c, same)):
        np.fill_diagonal(m, d)
    S = np.block([[a, c], [c.T, b]])
    if np.linalg.eigvalsh(S).min() < -1e-9:
        raise ValueError("impossible combination of correlations")
    return S


def draw(rng, nsim, n, k, rho1, rho2, rel1, rel2, same=0.3, state=0.0):
    """Data (nsim, n, 2 sessions, 2 conditions, k tasks). state = share of the session noise that is
    common to all tasks on that day."""
    L = np.linalg.cholesky(true_cov(k, rho1, rho2, same) + 1e-10 * np.eye(2 * k))
    T = (rng.normal(size=(nsim, n, 2 * k)) @ L.T).reshape(nsim, n, 1, 2, k)
    rel = np.stack([np.broadcast_to(rel1, k), np.broadcast_to(rel2, k)])
    e = rng.normal(size=(nsim, n, 2, 2, k)) * np.sqrt(1 - state)
    e = e + rng.normal(size=(nsim, n, 2, 1, 1)) * np.sqrt(state)
    return np.sqrt(rel) * T + np.sqrt(1 - rel) * e


def _from_moments(n, S1, S2, k):
    """(..., 3): mean corrected correlation in condition 1, condition 2, and their difference."""
    C = S2 / n[..., None, None] - S1[..., :, None] * S1[..., None, :] / n[..., None, None] ** 2
    sd = np.sqrt(np.einsum("...ii->...i", C))
    R = C / (sd[..., :, None] * sd[..., None, :])
    i, j = np.triu_indices(k, 1)
    out = []
    for d in (0, 1):
        s1, s2 = d * k, (2 + d) * k
        x = (R[..., s1 + i, s2 + j] + R[..., s2 + i, s1 + j]).sum(-1) / 2
        r = np.clip(R[..., s1 + np.arange(k), s2 + np.arange(k)], 0.02, None)
        out.append(x / np.sqrt(r[..., i] * r[..., j]).sum(-1))
    return np.stack([out[0], out[1], out[0] - out[1]], -1)


def analyse(X):
    """Estimates and jackknife standard errors for data shaped like draw(); each (nsim, 3)."""
    nsim, n = X.shape[:2]
    k = X.shape[-1]
    V = X.reshape(nsim, n, 4 * k)
    S1, S2 = V.sum(1), np.einsum("sna,snb->sab", V, V)
    est = _from_moments(np.full(nsim, float(n)), S1, S2, k)
    jk = _from_moments(np.full((nsim, n), n - 1.0), S1[:, None] - V,
                       S2[:, None] - V[..., :, None] * V[..., None, :], k)
    se = np.sqrt((n - 1) / n * ((jk - jk.mean(1, keepdims=True)) ** 2).sum(1))
    return est, se


def decision_power(n, rho1=0.5, rho2=0.1, rel1=0.5, rel2=0.6, k=4, same=0.3, state=0.0, threshold=0.15,
                   alpha=0.05, nsim=1000, seed=0):
    """Chance of each outcome for the difference D = mean r(cond 1) - mean r(cond 2)."""
    rng = np.random.default_rng(seed)
    E, SE = [], []
    left = nsim
    while left:
        m = min(left, max(1, 12000 // n))
        a, b = analyse(draw(rng, m, n, k, rho1, rho2, rel1, rel2, same, state))
        E.append(a), SE.append(b)
        left -= m
    E, SE = np.concatenate(E), np.concatenate(SE)
    D, s, z = E[:, 2], SE[:, 2], norm.ppf(1 - alpha / 2)
    lo, hi = D - z * s, D + z * s
    return dict(n=n, rho1=rho1, rho2=rho2, rel1=rel1, rel2=rel2, mean=D.mean(), sd=D.std(), se=np.median(s),
                coverage=((lo < rho1 - rho2) & (hi > rho1 - rho2)).mean(),
                point_over_threshold=(D >= threshold).mean(), above_zero=(lo > 0).mean(),
                adopt=((lo > 0) & (D >= threshold)).mean(), reject=(hi < threshold).mean(),
                above_threshold=(lo > threshold).mean())
