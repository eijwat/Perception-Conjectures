"""Where the thresholds in the revised candidates come from. Run: .venv/bin/python candidates/calc/thresholds.py [name]
Assumptions are the arguments; all are guesses unless the candidate cites a source."""
import sys
import numpy as np
from scipy.stats import norm
rng = np.random.default_rng(1)

def c0002(sims=4000):
    """One fixed figure with A=B and B=C at 50/50; is C versus A also 50/50? z = true shift of the third pair (probit),
    SD .2 across people, 100 trials each. Accept: lower 95 % limit > 50 %. Discard: whole interval inside 45-55 %."""
    for z in (0, .05, .1, .15, .25):
        for n in (60, 100):
            k = rng.binomial(100, norm.cdf(z + rng.normal(0, .2, (sims, n))))/100; m = k.mean(1); h = 2*k.std(1, ddof=1)/n**.5
            print(f"true {100*norm.cdf(z/1.04**.5):.1f} % n {n} P(accept) {np.mean(m-h > .5):.2f} P(discard) {np.mean((m-h > .45) & (m+h < .55)):.2f}")

def c0004(I=24, M=16, G=4, sims=200, perms=200):
    """Leave one manipulation out: clusters from the rest predict the held-out log ratio (column mean removed).
    Skill = 1 - SSE/SSE(column mean); null = illusion labels of the held-out column shuffled."""
    from scipy.cluster.vq import kmeans2
    def skill(Z, perm=None):
        s = 0
        for h in range(M):
            A = np.delete(Z, h, 1); lab = labs[h]; y = Z[:, h] if perm is None else Z[perm, h]
            p = np.array([y[(lab == lab[i]) & (np.arange(I) != i)].mean() if (lab == lab[i]).sum() > 1 else 0 for i in range(I)])
            s += ((y-p)**2).sum()
        return 1 - s/(Z**2).sum()
    for share in (0, .3, .5):                        # share of the stable variance that lies between clusters
        hit = []; sk = []
        for q in range(sims):
            g = np.arange(I) % G; Z = np.sqrt(share)*rng.normal(size=(G, M))[g] + np.sqrt(1-share)*rng.normal(size=(I, M)) + .5*rng.normal(size=(I, M))
            Z -= Z.mean(0); labs = [kmeans2(np.delete(Z, h, 1), G, seed=0, minit="++")[1] for h in range(M)]
            s = skill(Z); sk.append(s); hit.append(np.mean([skill(Z, rng.permutation(I)) >= s for _ in range(60)]) < .05)
        print("between-cluster share", share, "mean skill", round(np.mean(sk), 3), "P(perm p<.05)", np.mean(hit))

def c0019(sims=1500, L=8):
    """Person x place variance / person variance; 2 days; bootstrap over people. Discard if upper 95 % limit < 1."""
    for n in (40, 80):
        for ratio in (0, .25, .4, .6, 1.):
            up = []
            for _ in range(sims//5):
                y = rng.normal(size=(n, 1, 1)) + np.sqrt(ratio)*rng.normal(size=(n, L, 1)) + rng.normal(0, 1, (n, L, 2))
                y = y - y.mean((0, 2), keepdims=True); m = y.mean(1, keepdims=True); r = y-m
                pl = (r[..., 0]*r[..., 1]).sum(1)/(L-1); pp = m[:, 0, 0]*m[:, 0, 1] - pl/L
                ix = rng.integers(0, n, (400, n)); up.append(np.quantile(pl[ix].mean(1)/np.clip(pp[ix].mean(1), 1e-3, None), .975))
            print("n", n, "true ratio", ratio, "P(discard)", np.mean(np.array(up) < 1))

def c0013(sims=40000):
    """Total contradiction needed for d'=1 when it is split over N steps. noise per step sd=1 (1 JND)."""
    Ns = np.array([4, 8, 16, 32])
    def need(rule, spread):
        out = []
        for N in Ns:
            e = rng.normal(size=(sims, N)); lo, hi = 0, 200.
            f = (lambda z: np.abs(z).max(1)) if rule == "local max" else (lambda z: z.sum(1))
            s0 = f(e); c = np.median(s0)
            for _ in range(25):
                T = (lo+hi)/2; add = np.full(N, T/N) if spread else np.r_[T, np.zeros(N-1)]
                auc = norm.ppf(np.clip((f(e+add) > np.quantile(s0, .84)).mean(), 1e-6, 1-1e-6))
                lo, hi = (T, hi) if auc < 0 else (lo, T)       # hit 50 % at 16 % false alarms = d' 1
            out.append(lo)
        return np.array(out)
    for rule in ("local max", "global sum"):
        for sp in (True, False):
            t = need(rule, sp); print(rule, "spread" if sp else "one place", np.round(t, 2), "log-log slope", round(np.polyfit(np.log(Ns), np.log(t), 1)[0], 2))

if __name__ == "__main__":
    for k in sys.argv[1:] or ("c0002", "c0004", "c0019", "c0013"):
        print("==", k); globals()[k]()
