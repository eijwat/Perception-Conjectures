"""C0032: 明・暗に分かれた検出器(正確な鏡)の「和と差」を公開データに当てはめる。raw.csv のある場所で実行(c0032_reanalysis.py と同じ)。探索的。"""
import csv,numpy as np,itertools
from collections import defaultdict
D=defaultdict(lambda: defaultdict(list))
for r in csv.DictReader(open('raw.csv')):
    if not r['v_end'] or r['id']=='': continue
    a,b,d,v,i=float(r['grey11']),float(r['grey21']),r['direction'].strip(),float(r['v_end']),int(float(r['id']))
    if a>b: a,b,d=b,a,('r' if d=='l' else 'l')
    D[i][(round(a,3),round(b,3))].append(v if d=='l' else -v)
G=[i for i in D if 10<=i<=20]; rng=np.random.default_rng(1)
m=lambda i,k: np.mean(D[i][k])
def rep(n,x):
    x=np.array(x); b=rng.choice(x,(20000,len(x))).mean(1); print(n,'平均%.2f 95%%[%.2f,%.2f] 正%d/%d'%(x.mean(),*np.percentile(b,[2.5,97.5]),(x>0).sum(),len(x)), np.round(np.sort(x),2))
keys=sorted(D[G[0]]); print(keys)
K=lambda a,b:min(keys,key=lambda k:abs(k[0]-a)+abs(k[1]-b))

X=np.array(keys); Y=np.array([np.mean([m(i,k) for i in G]) for k in keys]); SE=np.array([np.std([m(i,k) for i in G],ddof=1)/len(G)**.5 for k in keys]); W=1/np.maximum(SE,.03)
def S(a,b,p,th,u=1.):
    f=np.stack([0*a,a,0*a+1,b])*2-1; z=np.maximum(f+th,0)/(1+th); z=z**u; d=np.roll(z,-1,0)-z; return (np.maximum(d,0)**p-np.maximum(-d,0)**p).sum(0)
def fit(ths,us):
    best=(1e9,)
    for p in np.linspace(.2,4,39):
        for th in ths:
            for u in us:
                L=S(X[:,0],X[:,1],p,th,u); D=S(1-X[:,1],1-X[:,0],p,th,u)   # 入れ替えた図(横ずらしは無関係)
                B=np.array([L+D,L-D]).T; c=np.linalg.lstsq(B*W[:,None],Y*W,rcond=None)[0]; s=(((B@c-Y)*W)**2).sum()
                if s<best[0]: best=(s,p,th,u,c,B@c)
    return best
print('観測',np.round(Y,2))
for n,t,u in(('しきい=灰色',[0.],[1.]),('しきい自由',np.linspace(-.3,.95,26),[1.]),('しきい+輝度のべき自由',np.linspace(-.3,.95,26),np.linspace(.3,3,19))):
    b=fit(t,u); print('明暗分離',n,'chi2=%.0f p=%.2f th=%.2f u=%.2f'%b[:4],'和の係数%.2f 差の係数%.2f'%tuple(b[4]),np.round(b[5],2))

