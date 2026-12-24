"""C0028 の補助の解析(メイン)。PREREG 追記3の条件: (光だけ)−(b) と、仮説AIの別の作りの網の (a)−(b)。どちらも計画の判定とは別。"""
import glob, numpy as np, pandas as pd
from scipy import stats
def ci(x): m, h = x.mean(), stats.sem(x)*stats.t.ppf(.975, len(x)-1); return f'{m:+.4f} [{m-h:+.4f}, {m+h:+.4f}] n={len(x)} 正の割合 {np.mean(x>0):.2f}'
d = pd.concat(map(pd.read_csv, sorted(glob.glob('analysis/designer/C0028/runs/illusion_*.csv'))))
g = d.groupby(['seed', 'condition']).mean(numeric_only=True)
for col in ('white_w2_h4', 'white_w3_h4', 'white_w4_h4', 'sbc_4', 'check_2', 'check_3', 'check_4'):
    t = g[col].unstack()
    print(col, '\n  a-b    ', ci(t['a']-t['b']), '\n  光だけ-b', ci(t['light']-t['b']), '\n  絶対 none/b/a/light', t[['none', 'b', 'a', 'light']].mean().round(3).tolist())
w = [c for c in d if c.startswith('white')]
print('人の向き(95%区間>0)の図の数/9:', {c: sum(stats.ttest_1samp(g.xs(c, level='condition')[k], 0).statistic > 1.97 for k in w) for c in ('none', 'b', 'a', 'light')})
def raw(c): return {int(l.split()[1]): list(map(float, l.split()[3:])) for f in glob.glob(f'candidates/calc/c0028_raw/net_{c}_*.txt') for l in open(f) if l.strip()}
o, s = raw('own'), raw('same'); k = sorted(set(o) & set(s)); o, s = (np.array([q[i] for i in k]) for q in (o, s))
for j, n in enumerate(('ホワイト(主)', '同時対比', 'ホワイト(幅3)')):
    print('別の網 (a)-(b)', n, ci(o[:, j]-s[:, j]), '| 対応なし p=%.3f' % stats.ttest_ind(o[:, j], s[:, j], equal_var=False).pvalue)
