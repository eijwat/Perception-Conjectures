"""Mutual distortion law (C0003): bias_1 / bias_2 = -(sigma_1 / sigma_2) ** p, with p = 2 predicted.

No ratio of biases is ever formed. For each person and condition the law says
    r = bias_2 * sigma_1**p + c * bias_1 * sigma_2**p = 0,
which is well behaved when either bias is near zero (r**2 / var(r) is the profile likelihood after
the unknown strength of the interaction has been removed).

Two safeguards. sigma is the GROUP mean JND of that part and noise level: a single person's JND is too
noisy, and using it either flattens p or lets the fit run away to absurd exponents. And every person has
a free constant c: it absorbs personal asymmetries, so p is identified only by the noise manipulation.
Under the law the constants scatter around 1.
Units: the low-noise JND of either part is 1.
"""
import numpy as np
from scipy.optimize import brentq
from scipy.stats import norm

P_GRID = np.linspace(-3, 6, 91)
LOGC_GRID = np.linspace(-4, 4, 65)


def fisher(trials, levels=np.linspace(-2.5, 2.5, 7), lapse=0.02):
    """Best-case SE of PSE (in sigma) and of log sigma for a constant-stimuli block."""
    p = lapse / 2 + (1 - lapse) * norm.cdf(levels)
    w = trials / len(levels) * ((1 - lapse) * norm.pdf(levels)) ** 2 / (p * (1 - p))
    return 1 / np.sqrt(w.sum()), 1 / np.sqrt((w * levels ** 2).sum())


def total_repulsion(v, base, decay, attenuation=1.0):
    """Total separation gain x when the push falls as exp(-x / decay); `base` = gain at v1 + v2 = 2."""
    g0 = base / 2 * np.exp(base / decay)
    return brentq(lambda x: x - attenuation * v * g0 * np.exp(-x / decay), 0, 1e4)


CONDITIONS = ((0, 0), (0, 1), (1, 0), (1, 1))        # noise on part 1, part 2


def simulate(rng, n, trials, base=3.0, decay=2.5, noise=1.5, keep=0.7, p=2.0, c=1.0, late=0.0, late_added=0.0,
             sd_strength=0.4, sd_jnd=0.25, one_way=False):
    """Estimates for n people in 4 conditions: distortions b (n,4,2), JNDs s (n,4,2), SE of b.

    12 blocks of `trials` per person: each part alone at two noise levels, and 4 pair conditions x 2 parts.

    base  : total repulsion at low noise, in JND.   noise : factor by which added noise raises the JND.
    keep  : share of the push that survives noise on one part (noise tends to turn repulsion to attraction).
    late  : share of the low-noise measured VARIANCE that arises after the distortion was divided.
    late_added : the same share for the variance that the experimental noise adds.
    p, c  : exponent and constant of the truth (law: 2 and 1). one_way: part 2 never moves.
    """
    u, us = fisher(trials)
    b, tot = np.empty((n, 4, 2)), np.empty((n, 4, 2))
    unit = np.exp(rng.normal(0, sd_jnd, (n, 2)))
    gain = np.exp(rng.normal(0, sd_strength, n))
    for i in range(n):
        for j, (h1, h2) in enumerate(CONDITIONS):
            tot[i, j] = unit[i] * np.where([h1, h2], noise, 1.0)
            early = np.sqrt((1 - late) * unit[i] ** 2 + (1 - late_added) * (tot[i, j] ** 2 - unit[i] ** 2))
            x = total_repulsion((early ** 2).sum(), base * gain[i], decay, keep ** (h1 + h2))
            w1, w2 = early[0] ** p, c * early[1] ** p
            b[i, j] = (x, 0) if one_way else (x * w1 / (w1 + w2), -x * w2 / (w1 + w2))
    level = np.array(CONDITIONS)                      # noise level of part 1, part 2 in each condition
    true = np.stack([unit, unit * noise], 1)          # alone blocks: (n, noise level, part)
    alone_pse = rng.normal(size=true.shape) * u * true
    jnd = true * np.exp(rng.normal(size=true.shape) * us)
    pick = lambda z: np.stack([z[:, level[:, q], q] for q in (0, 1)], -1)      # -> (n, 4, 2)
    pair = b + rng.normal(size=b.shape) * u * tot
    return pair - pick(alone_pse), pick(jnd), np.sqrt(2) * u * pick(jnd)


def misfit(b, s, se):
    """Per person: chi-square on the grid of p, minimised over that person's constant; and the constant."""
    m = np.exp(np.log(s).mean(0))                     # group JND, (4, 2)
    c = np.exp(LOGC_GRID)
    out, best = np.empty((len(b), len(P_GRID))), np.empty((len(b), len(P_GRID)))
    for k, p in enumerate(P_GRID):
        a1, a2 = m[:, 0] ** p, m[:, 1] ** p
        x, y = (b[..., 1] * a1)[..., None], (b[..., 0] * a2)[..., None] * c
        v = (se[..., 1] * a1)[..., None] ** 2 + ((se[..., 0] * a2)[..., None] * c) ** 2
        q = ((x + y) ** 2 / v).sum(1)
        out[:, k], best[:, k] = q.min(1), LOGC_GRID[q.argmin(1)]
    return out, best


def fit(b, s, se, boot=300, rng=None):
    """p, its bootstrap interval over people, and the median personal constant c."""
    rng = rng or np.random.default_rng(0)
    M, C = misfit(b, s, se)
    W = np.vstack([np.ones(len(b)), rng.multinomial(len(b), np.full(len(b), 1 / len(b)), boot)])
    k = (W @ M).argmin(1)
    p = P_GRID[k]
    # the noise effect on the JND is itself uncertain: p * log(noise factor) is what the data fix
    h = np.log(s[:, [1, 2], [1, 0]] / s[:, 0, [1, 0]]).mean(1)
    p = p * h.mean() * W.sum(1) / (W @ h)
    return p[0], *np.quantile(p[1:], [0.025, 0.975]), float(np.exp(np.median(C[:, k[0]])))


def law_power(n, trials, nsim=60, seed=0, **kw):
    """Chance that the interval for p lies above 1 (law favoured) or below 1 (law rejected), and how
    often the added noise on part 2 visibly increases the distortion of part 2 (one-sided 5 %)."""
    rng = np.random.default_rng(seed)
    P, up = [], []
    for _ in range(nsim):
        d = simulate(rng, n, trials, **kw)
        P.append(fit(*d, rng=rng)[:3])
        g = -(d[0][:, 1, 1] - d[0][:, 0, 1])                  # surround noisy minus both clean
        up.append(g.mean() / (g.std(ddof=1) / np.sqrt(n)) > norm.ppf(.95))
    P = np.array(P)
    return dict(p_median=np.median(P[:, 0]), p_sd=P[:, 0].std(), above_1=(P[:, 1] > 1).mean(),
                below_1=(P[:, 2] < 1).mean(), has_2=((P[:, 1] <= 2) & (P[:, 2] >= 2)).mean(),
                part2_increases=np.mean(up))
