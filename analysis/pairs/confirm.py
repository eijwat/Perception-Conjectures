import sys;sys.path.insert(0,'analysis/pairs')
from measure import *;from scipy.stats import spearmanr
g=[f'n{i:02d}' for i in list(range(24,40))+list(range(64,88))];n,V,h,_=M(g);v={k:V[:,j] for j,k in enumerate(n)};v['引きこみ']=-v['誘導'];v['残り']=-v['残効'];B=np.random.default_rng(0).integers(0,40,(5000,40))
for a,b in (('蛇','引きこみ'),('看柱','重ね縞'),('薄いと遅い','基本波ぬき'),('薄いと遅い','足踏み'),('蛇','残り')):
    s=spearmanr(v[a],v[b]);print(a,'×',b,round(s[0],2),'p',round(s[1],4),'幅',np.percentile([spearmanr(v[a][q],v[b][q])[0] for q in B],[2.5,97.5]).round(2))
print('正の割合と中央',*[f'{k} {(x>0).mean():.2f} {np.median(x):.2f};' for k,x in v.items()])
