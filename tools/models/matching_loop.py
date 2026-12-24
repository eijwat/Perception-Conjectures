"""A -> B -> C -> A matching loops for observers that give ONE value to each place in the image.

Targets are uniform patches, so the image is base + sum(L_k * patch_k). Filter responses are linear in
the image, which makes both the patch means and the image RMS exact functions of the three target
luminances: thousands of matches need no further filtering.
"""
import numpy as np
from scipy.optimize import brentq

from .brightness import _luma, dog, oriented_responses


class FilterObserver:
    """kind: 'odog' (globally normalised), 'odog_raw' (no normalisation) or 'dog'. log=True filters
    log luminance instead of luminance."""

    def __init__(self, base, patches, ppd, kind="odog", log=False):
        self.log, self.norm = log, kind == "odog"
        f = np.log if log else (lambda v: v)
        P = [np.asarray(p, float) for p in patches]           # 1 inside a patch, 0 outside
        b = f(_luma(base)) * (1 - sum(P))
        maps = [[dog(c, ppd)] if kind == "dog" else list(oriented_responses(c, ppd)) for c in [b, *P]]
        self.M, self.G = [], []
        for o in range(len(maps[0])):
            r = np.stack([m[o] for m in maps])
            self.M.append(np.array([[c[p > 0.5].mean() for c in r] for p in P]))
            self.G.append(np.einsum("ahw,bhw->ab", r, r) / r[0].size)

    def values(self, L):
        x = np.concatenate([[1.0], np.log(L) if self.log else L])
        return sum(M @ x / (np.sqrt(x @ G @ x) if self.norm else 1) for M, G in zip(self.M, self.G))


class AnchoringObserver:
    """Highest luminance in a framework = white. Value = weighted mean of log lightness in the local
    and global framework. surrounds[k] = luminances in target k's local framework besides targets;
    members[k] = targets that belong to that framework."""

    def __init__(self, surrounds, members=((0,), (1,), (2,)), background=(), local_weight=0.5):
        self.s, self.m, self.w = surrounds, members, local_weight
        self.g = max([*background, *(v for s in surrounds for v in s)])

    def values(self, L):
        G = max(self.g, *L)
        loc = [max([*self.s[k], *(L[j] for j in self.m[k])]) for k in range(3)]
        return np.array([self.w * np.log(L[k] / loc[k]) + (1 - self.w) * np.log(L[k] / G) for k in range(3)])


class RelationalObserver:
    """Not one value per place: comparing (i, j) adds a pair-specific, antisymmetric log offset."""

    def __init__(self, observer, twist):
        self.o, self.t = observer, twist

    def values(self, L):
        return self.o.values(L)

    def difference(self, L, i, j):
        return self.o.values(L)[i] - self.o.values(L)[j] + (self.t if (j - i) % 3 == 1 else -self.t)


def difference(obs, L, i, j):
    if hasattr(obs, "difference"):
        return obs.difference(L, i, j)
    v = obs.values(L)
    return v[i] - v[j]


def match(obs, L, adjust, reference, lo=0.004, hi=1.0):
    """Luminance of `adjust` that looks equal to `reference`; NaN if there is no match in range."""
    def f(q):
        M = np.array(L, float)
        M[adjust] = np.exp(q)
        return difference(obs, M, adjust, reference)
    a, b = np.log(lo), np.log(hi)
    if f(a) * f(b) > 0:
        return np.nan
    return float(np.exp(brentq(f, a, b, xtol=1e-10)))


def loop(obs, start, order=(0, 1, 2), n_loops=1):
    """Successive matches around the loop. Returns log10 residual of each round and the size (log10)
    of the largest single match offset in round one."""
    L = np.array(start, float)
    res, size = [], 0.0
    a, b, c = order
    for r in range(n_loops):
        first = L[a]
        for adj, ref in ((b, a), (c, b), (a, c)):
            L[adj] = match(obs, L, adj, ref)
            if np.isnan(L[adj]):
                return np.full(n_loops, np.nan), np.nan
            if r == 0:
                size = max(size, abs(np.log10(L[adj] / L[ref])))
        res.append(np.log10(L[a] / first))
    return np.array(res), size


def cycle_sum(obs, L):
    """Sum of the three differences A-B, B-C, C-A on one unchanged image."""
    return sum(difference(obs, np.asarray(L, float), i, j) for i, j in ((0, 1), (1, 2), (2, 0)))
