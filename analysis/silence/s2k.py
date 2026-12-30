"""比でなく合計で: 残った蛇 = Σ(もとの向きの符号×蛇) ÷ Σ|もとの蛇|。小さい網の比が暴れない。"""
import sys;sys.path.insert(0,'analysis/silence')
from s2j import *
sg=np.sign(s[:,:1]);B=np.random.default_rng(0).integers(0,len(N),(2000,len(N)))
def rem(x,b=None): b=np.arange(len(N)) if b is None else b;return (sg*x)[b].sum(0)/abs(x[b,0]).sum() if 0 else (sg*x)[b].sum(0)/(sg[:,0]*x[:,0])[b].sum()
def mot(b=None): b=np.arange(len(N)) if b is None else b;return m[b].sum(0)/m[b][:,0].sum(0)
a=rem(s);mm=mot();ci=np.percentile([rem(s,b)-mot(b)[:,:2].mean(1) for b in B],[.5,99.5],0);t4,t5=rem(s4),rem(s5);less=(sg*s<sg*s[:,:1]).mean(0);big=abs(s[:,0])>np.quantile(abs(s[:,0]),.25);l2=(sg*s<sg*s[:,:1])[big].mean(0)
print('型 | 本物(2,4) 遅い.5 薄い | 残った蛇 T4 T5 | 蛇-本物 99%幅 | 蛇が減った網 全部 大きい3/4 |',*want)
for i in np.argsort(a-mm[:,:2].mean(1)):
    if i==0 or mm[i,:2].mean()<.7 or abs(a[i]-mm[i,:2].mean())<.06: continue
    print(f'{T[i]:9s}| {mm[i,:2].mean():.2f} {mm[i,2]:.2f} {mm[i,3]:.2f} | {a[i]:.2f} {t4[i]:.2f} {t5[i]:.2f} | {a[i]-mm[i,:2].mean():+.2f} [{ci[0,i]:+.2f},{ci[1,i]:+.2f}] | {less[i]:.2f} {l2[i]:.2f} |',*[f'{((sg*s)[G==g,i].sum()/abs(s[G==g,0]).sum()):.2f}' for g in want])
print('動きも消える型:',*[f'{T[i]} 動き{mm[i,:2].mean():.2f} 蛇{a[i]:.2f};' for i in range(1,66) if mm[i,:2].mean()<.7])
