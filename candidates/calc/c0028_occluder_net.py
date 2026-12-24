"""C0028: does White's illusion need occluders under their OWN light? Small MLPs (numpy), centre reflectance.
Conditions (20 % of scenes get thin strips): own = strips with an independent light, same = identical strips under the
light of the scene behind them, none = no strips. Fixed before running: test set, 12 seeds, primary = mean effect.
Effect = estimate(human-lighter patch) - estimate(human-darker patch), log reflectance; + = human direction."""
import sys, numpy as np
P = 21; Y, X = (np.mgrid[:P, :P] - P // 2).astype('f4')
import os; SHARE = float(os.environ.get("SHARE", ".2"))   # share of scenes with strips
LO, HI = np.log(.05), np.log(.95)

class F:                                  # float32 uniform numbers (speed)
    def __init__(s, r): s.r = r; s.random = r.random
    def uniform(s, a, b, size): return (a + (b-a)*s.r.random(size, dtype='f4')).astype('f4')
    def normal(s, a, b, size): return b*s.r.standard_normal(size, dtype='f4')

def light(rng, n):                       # piecewise illumination: soft or hard edge between two levels
    a, b = rng.uniform(np.log(.1), 0, (2, n, 1, 1)); t = rng.uniform(0, np.pi, (n, 1, 1))
    s = np.exp(rng.uniform(-1.5, 2, (n, 1, 1))); d = X*np.cos(t) + Y*np.sin(t) - rng.uniform(-14, 14, (n, 1, 1))
    return a + (b - a) / (1 + np.exp(-np.clip(d / s, -30, 30)))

def scenes(rng, n, cond, leaves=14):
    R = np.broadcast_to(rng.uniform(LO, HI, (n, 1, 1)), (n, P, P)).copy()
    for _ in range(leaves):
        cx, cy = rng.uniform(-14, 14, (2, n, 1, 1)); w, h = rng.uniform(1.5, 9, (2, n, 1, 1)); t = rng.uniform(0, np.pi, (n, 1, 1))
        u = (X-cx)*np.cos(t) + (Y-cy)*np.sin(t); v = -(X-cx)*np.sin(t) + (Y-cy)*np.cos(t)
        R = np.where((abs(u) < w) & (abs(v) < h), rng.uniform(LO, HI, (n, 1, 1)), R)
    L = light(rng, n)
    has = rng.random((n, 1, 1)) < SHARE; L2 = light(rng, n)
    for _ in range(3):                   # drawn in every condition so that the random streams stay matched
        t = rng.uniform(0, np.pi, (n, 1, 1)); d = X*np.cos(t) + Y*np.sin(t) - rng.uniform(-12, 12, (n, 1, 1))
        m = (abs(d) < rng.uniform(1, 2.75, (n, 1, 1))) & has; r = rng.uniform(LO, HI, (n, 1, 1))
        if cond != "none": R = np.where(m, r, R)
        if cond == "own": L = np.where(m, L2, L)
    I = R + L + rng.normal(0, .02, R.shape)
    return I.reshape(n, -1).astype("f4"), R[:, P//2, P//2].astype("f4")

def tests():
    out = {}; d, l, t = np.log([.06, .7, .2])
    for w in (3, 4, 5):
        for h in (1.5, 2.5):
            for ori in (0, 1):
                k = np.floor((X + w/2) / w).astype(int) % 2 == 0          # bar through the centre
                p = k & (abs(X) <= w/2) & (abs(Y) <= h*w/2)
                a, b = np.where(p, t, np.where(k, d, l)), np.where(p, t, np.where(k, l, d))
                out["white", w, h, ori] = (a.T, b.T) if ori else (a, b)
        p = (abs(X) <= w) & (abs(Y) <= w)
        out["sbc", w] = np.where(p, t, d), np.where(p, t, l)
    return out

def train(cond, seed, steps=8000, B=256, H=(256, 64)):
    rng = F(np.random.default_rng([seed, 7])); wr = np.random.default_rng([seed, 1])
    sz = (P*P,) + H + (1,); W = [(wr.normal(0, np.sqrt(2/a), (a, b))).astype("f4") for a, b in zip(sz, sz[1:])]
    W[-1] *= .1; b = [np.zeros(s, "f4") for s in sz[1:]]; b[-1] += (LO+HI)/2; th = W + b
    m = [0*x for x in th]; v = [0*x for x in th]; I0 = -2.2
    def fwd(x):
        A = [(x - I0)]
        for i in range(3):
            z = A[-1] @ th[i] + th[3+i]; A.append(np.maximum(z, 0) if i < 2 else z)
        return A
    for s in range(1, steps+1):
        if (s-1) % 8 == 0: xb, yb = scenes(rng, B*8, cond)
        j = (s-1) % 8; x, y = xb[j*B:(j+1)*B], yb[j*B:(j+1)*B]
        A = fwd(x); g = 2*(A[3][:, 0] - y)[:, None]/B; G = [None]*6
        for i in (2, 1, 0):
            G[i] = A[i].T @ g; G[3+i] = g.sum(0)
            if i: g = (g @ th[i].T) * (A[i] > 0)
        lr = 1e-3 * min(1, 2*(1 - s/steps) + .02)
        for q in range(6):
            m[q] += .1*(G[q]-m[q]); v[q] += .001*(G[q]**2-v[q])
            th[q] -= (lr*(m[q]/(1-.9**s))/(np.sqrt(v[q]/(1-.999**s))+1e-8)).astype("f4")
    xt, yt = scenes(F(np.random.default_rng(99)), 4000, cond); r2 = 1 - ((fwd(xt)[3][:, 0]-yt)**2).mean()/yt.var()
    e = {k: float(fwd(a.reshape(1, -1))[3][0, 0] - fwd(c.reshape(1, -1))[3][0, 0]) for k, (a, c) in tests().items()}
    wv = [z for k, z in e.items() if k[0] == "white"]; sv = [z for k, z in e.items() if k[0] == "sbc"]
    narrow = [z for k, z in e.items() if k[0] == "white" and k[1] == 3]
    print(cond, seed, f"{r2:.3f} {np.mean(wv):.4f} {np.mean(sv):.4f} {np.mean(narrow):.4f}", flush=True)

if __name__ == "__main__":
    c, a, z = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    for s in range(a, z): train(c, s, *(map(int, sys.argv[4:5])))
