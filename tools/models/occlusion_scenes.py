"""Synthetic scenes with thin occluding strips, and a small NumPy network that estimates reflectance.

Written from the description in Corney & Lotto (2007, doi:10.1371/journal.pcbi.0030180): dead-leaves
reflectance with radius density 1/r^3, blurred dead-leaves light, 20 x 20 px input, strips over about
10 % of the image in one fifth of the scenes. It is NOT their code; optimiser, strip widths and map
size are our own choices.

Conditions share the same surfaces, light, strips and strip surfaces; only this changes:
  flat        no strips
  separate    strips have their own surface and their OWN light (independent of the light behind)
  shared      the same strips lit by the SAME light as the surfaces behind
  light_only  no new surface in the strips, only the separate light
"""
import numpy as np
from scipy.ndimage import uniform_filter

SIZE = 20
C = SIZE // 2


def dead_leaves(rng, count, size=SIZE, r_min=0.5, r_max=250.0, max_leaves=5000):
    """`count` independent windows (count, size, size) into endless dead-leaves pictures.

    Leaves are laid front to back until each window is full. Only leaves that can touch the window
    are drawn: radius density r^-3 times the area of centres from which the window is reachable.
    """
    grid = np.geomspace(r_min, r_max, 400)
    w = grid ** -3 * (size + 2 * grid) ** 2 * grid            # last factor: log-spaced grid
    cdf = np.cumsum(w) / w.sum()
    out, full = np.empty((count, size * size), "f4"), np.zeros((count, size * size), bool)
    yy, xx = (v.ravel().astype("f4") for v in np.mgrid[:size, :size])
    live = np.arange(count)
    for _ in range(max_leaves):
        r = grid[np.searchsorted(cdf, rng.random(len(live)))]
        cx, cy = (rng.uniform(-r, size - 1 + r).astype("f4") for _ in range(2))
        v = rng.random(len(live)).astype("f4")
        hit = np.flatnonzero((np.abs(cx - (size - 1) / 2) < r + size / 2) & (np.abs(cy - (size - 1) / 2) < r + size / 2))
        new = ((xx - cx[hit, None]) ** 2 + (yy - cy[hit, None]) ** 2 <= (r[hit, None] ** 2).astype("f4")) & ~full[live[hit]]
        i, j = np.nonzero(new)
        out[live[hit[i]], j], full[live[hit[i]], j] = v[hit[i]], True
        done = full[live].all(1)
        if done.any():
            live = live[~done]
        if not len(live):
            return out.reshape(count, size, size)
    raise RuntimeError("windows not filled: raise max_leaves")


def light(rng, count, r_min=1.8):
    z = dead_leaves(rng, count, SIZE + 8, r_min)
    return uniform_filter(z, (0, 8, 8), mode="nearest")[:, 4:-4, 4:-4]


def strips(rng, count, coverage=0.10, widths=(1, 4)):
    """Horizontal and vertical strips; expected coverage as given, so many windows contain none."""
    m = np.zeros((count, SIZE, SIZE), bool)
    wid = np.arange(widths[0], widths[1] + 1)
    hits = wid + SIZE - 1                                # start positions that touch the window
    p = hits / hits.sum()
    share = (p * wid * SIZE / hits).sum() / SIZE         # mean share of the window per strip
    for i, k in enumerate(rng.poisson(-np.log(1 - coverage) / share, count)):
        for w in rng.choice(wid, k, p=p):
            a = rng.integers(1 - w, SIZE)
            q = np.s_[max(a, 0):a + w]
            if rng.random() < 0.5:
                m[i, q] = True
            else:
                m[i, :, q] = True
    return m


def make_scenes(seed, count=20000, strip_share=0.2, r_min=0.5, light_r_min=1.8):
    """Ingredients that every condition shares. Second surface, light and strips: strip scenes only."""
    rng = np.random.default_rng(seed)
    k = int(count * strip_share)
    return dict(R1=dead_leaves(rng, count, r_min=r_min), I1=light(rng, count, light_r_min),
                R2=dead_leaves(rng, k, r_min=r_min), I2=light(rng, k, light_r_min), M=strips(rng, k))


def patches(scenes, condition):
    """Images (n, 400) and the reflectance of the surface seen at the centre pixel."""
    R, L, k, M = scenes["R1"].copy(), scenes["I1"].copy(), len(scenes["M"]), scenes["M"]
    if condition in ("separate", "shared"):
        R[:k] = np.where(M, scenes["R2"], R[:k])
    if condition in ("separate", "light_only"):
        L[:k] = np.where(M, scenes["I2"], L[:k])
    elif condition not in ("flat", "shared"):
        raise ValueError(condition)
    return (R * L).reshape(len(R), -1), R[:, C, C]


class Net:
    """One tanh hidden layer, logistic output, Adam on squared error."""

    def __init__(self, hidden, seed):
        r = np.random.default_rng(seed)
        self.p = [r.normal(0, 0.05, (SIZE * SIZE, hidden)).astype("f4"), np.zeros(hidden, "f4"),
                  r.normal(0, 0.5, hidden).astype("f4"), np.zeros(1, "f4")]
        self.rng = r

    def _forward(self, X):
        h = np.tanh((X - 0.25) @ self.p[0] + self.p[1])
        return h, 1 / (1 + np.exp(-(h @ self.p[2] + self.p[3])))

    def predict(self, X):
        return self._forward(np.asarray(X, "f4").reshape(-1, SIZE * SIZE))[1]

    def train(self, X, Y, epochs=60, batch=100, lr=2e-3):
        m, v, t = [0 * q for q in self.p], [0 * q for q in self.p], 0
        for e in range(epochs):
            a = lr * 0.5 * (1 + np.cos(np.pi * e / epochs))
            o = self.rng.permutation(len(X))
            for i in range(0, len(X), batch):
                x, y = X[o[i:i + batch]], Y[o[i:i + batch]]
                h, q = self._forward(x)
                d = (q - y) * q * (1 - q) * 2 / len(x)
                gh = d[:, None] * self.p[2] * (1 - h * h)
                g = [(x - 0.25).T @ gh, gh.sum(0), h.T @ d, d.sum(keepdims=True)]
                t += 1
                for j in range(4):
                    m[j] = 0.9 * m[j] + 0.1 * g[j]
                    v[j] = 0.999 * v[j] + 0.001 * g[j] ** 2
                    self.p[j] = self.p[j] - (a * m[j] / (1 - 0.9 ** t)
                                             / (np.sqrt(v[j] / (1 - 0.999 ** t)) + 1e-8)).astype("f4")
        return self


# ---- test images: the same centre value in two contexts. First = the one people see as LIGHTER.
def _bars(w, phase):
    return ((np.arange(SIZE) - C + phase + w // 2) // w) % 2 == 0


def white_pair(w=2, h=4, dark=0.1, light_=0.5, target=0.25):
    out = []
    for own, other in ((dark, light_), (light_, dark)):      # on a dark bar, on a light bar
        row = np.where(_bars(w, 0), own, other)
        z = np.repeat(row[None], SIZE, 0)
        z[np.ix_(np.abs(np.arange(SIZE) - C + 0.25) < h / 2, (np.arange(SIZE) - C + w // 2) // w == 0)] = target
        out.append(z)
    return np.stack(out)


def contrast_pair(s=4, dark=0.1, light_=0.5, target=0.25):
    out = []
    for b in (dark, light_):
        z = np.full((SIZE, SIZE), b)
        k = np.abs(np.arange(SIZE) - C + 0.25) < s / 2
        z[np.ix_(k, k)] = target
        out.append(z)
    return np.stack(out)


def checker_pair(w=2, dark=0.1, light_=0.5, target=0.25):
    """Target replaces one check. First: neighbours light (looks lighter: assimilation)."""
    b = (np.arange(SIZE) - C + w // 2) // w
    par = (b[:, None] + b[None]) % 2 == 0
    out = []
    for own, other in ((dark, light_), (light_, dark)):
        z = np.where(par, own, other)
        z[np.ix_(b == 0, b == 0)] = target
        out.append(z)
    return np.stack(out)


def illusion(net, pair):
    """Predicted reflectance difference; + = usual human direction."""
    a, b = net.predict(pair)
    return float(a - b)
