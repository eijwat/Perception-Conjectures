"""手がかり G01(速い答えと遅い答えで錯視の量が逆に動く)のメインの独立の点検。探索AIの 31〜37 は使わない。
違い: 反応時間は「人の中で標準化した対数」を、d×s の同じ条件の中だけで5つに分ける(難しさの混ざりを除く)。
錯視の量 = b/a(P(正答)=λ/2+(1-λ)Φ(a d^p − b s)、p は錯視ごと、λ・a・b は5分位ごと)。区間は人のブートストラップ。
もう一つ、式を使わない指標: 妨害側と助け側の誤答率の差(同じ d、同じ |s| の段階で平均)。"""
import sys, numpy as np, pandas as pd
from multiprocessing import Pool
from scipy.optimize import minimize
from scipy.special import ndtr
sys.path.insert(0, 'analysis/explorer')
import importlib; L = importlib.import_module('30_ig_load')
def nll(q, D, S, k, n, p):
    a, b, l = np.exp(q[0]), q[1], .5/(1+np.exp(-q[2])); P = np.clip(l/2+(1-l)*ndtr(a*D**p-b*S), 1e-6, 1-1e-6)
    return -(k*np.log(P)+(n-k)*np.log(1-P)).sum() + .02*(q[2]+3)**2
def fit(D, S, k, n, p, q0=(1, 1, -3)):
    r = minimize(nll, q0, (D, S, k, n, p), method='L-BFGS-B'); return r
def job(t):
    name, ill, g = t; rng = np.random.default_rng(1)
    if g.rt.median() < 20: g = g.assign(rt=g.rt*1000)          # com は秒
    g = g[(g.rt > 200) & (g.rt < 4000)].copy(); g['d'] = g.d.abs(); assert g.err[g.s > 0].mean() > g.err[g.s < 0].mean()   # s は初めから + = 妨害
    bad = g[g.s.abs() <= g.s.abs().quantile(.3)].groupby('P').err.mean(); g = g[g.P.isin(bad.index[bad < .4])]
    g['d'] /= g.d.max(); g['s'] /= g.s.abs().max(); l = np.log(g.rt); g['z'] = (l-l.groupby(g.P).transform('mean'))/l.groupby(g.P).transform('std')
    g['db'] = pd.qcut(g.d, 6, labels=False, duplicates='drop'); g['sb'] = pd.cut(g.s, [-1.01, -.6, -.2, .2, .6, 1.01], labels=False)
    g['q'] = g.groupby(['db', 'sb']).z.rank(pct=True).mul(5).clip(upper=4.999).astype(int); g['ok'] = 1-g.err
    pid, uP = pd.factorize(g.P); g['pid'] = pid; g['w'] = 1
    c = g.groupby(['pid', 'q', 'd', 's'], as_index=False).agg(k=('ok', 'sum'), n=('ok', 'size'))
    ps = [.5, .75, 1, 1.5]; p = ps[int(np.argmin([fit(*(c[x].values for x in ('d', 's', 'k', 'n')), p_).fun for p_ in ps]))]
    Q = [c[c.q == i] for i in range(5)]; A = [tuple(x[k].values for k in ('d', 's', 'k', 'n', 'pid')) for x in Q]
    base = [fit(*a[:4], p) for a in A]; est = np.array([r.x[1]/np.exp(r.x[0]) for r in base])
    B = []
    for _ in range(60):
        w = np.bincount(rng.integers(0, len(uP), len(uP)), minlength=len(uP))
        B.append([(lambda r: r.x[1]/np.exp(r.x[0]))(fit(a[0], a[1], a[2]*w[a[4]], a[3]*w[a[4]], p, r0.x)) for a, r0 in zip(A, base)])
    B = np.array(B); f = lambda x: '%+.2f [%+.2f,%+.2f]' % (x[0], *np.percentile(x[1:], [2.5, 97.5]))
    one = lambda i, j: f(np.r_[est[j]-est[i], B[:, j]-B[:, i]])
    e = g[g.sb != 2].assign(side=lambda x: x.s > 0, a=lambda x: abs(x.sb-2)).groupby(['q', 'db', 'a', 'side']).err.mean().unstack(); mf = (e[True]-e[False]).groupby('q').mean()
    return f"{name:16s}{ill:14s} n={len(uP):4d} p={p:<4} b/a {np.round(est,2)}  Q5-Q1 {one(0,4)}  Q3-Q1 {one(0,2)}  誤答差 {mf.round(2).tolist()}"
if __name__ == '__main__':
    v, c = L.val(), L.com(); T = [('val', i, g) for i, g in v.groupby('ill')]
    c = c[~c.Dataset.str.contains('alid')]; T += [(str(d)[:15], i, g) for (d, i), g in c.groupby(['Dataset', 'ill']) if g.P.nunique() >= 90]
    with Pool(4) as P: print('\n'.join(P.imap(job, T)))
