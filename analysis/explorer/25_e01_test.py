"""PLAN_E01.md の検定"""
import glob
from common import *
from scipy.stats import rankdata
m=load_meta(); m['i']=np.arange(len(m)); d=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(OUT+'mir2_*.csv'))]).merge(pd.read_csv(OUT+'style.csv'),on='i').merge(m[['i','picture','grp','fam','K','page','frames','half']],on='i')
assert (d['np'][d.f.notna()]==d.np2[d.f.notna()]).mean()>.98, (d['np']==d.np2).mean()
d=d[(d.frames<=1)&d.f.notna()&d.inv.notna()&(d.grp=='illusion')].copy(); d['page']=d.page.fillna(d.picture).astype(str)
nk=set(pd.read_csv(OUT+'nonk_named_kitaoka.csv').picture); d=d[~((d.K==0)&d.picture.isin(nk))]
d['s']=pd.cut(d.f,[-1,.15,.25,.35,.42,1],labels=False)*2+(d.w>=.6)
def auc(a,b): r=rankdata(np.r_[a,b]); return (r[:len(a)].sum()-len(a)*(len(a)+1)/2)/len(a)/len(b)
def strat(x,y,g,s):
    n=v=0
    for k in np.unique(s):
        a=y[(s==k)&g];b=y[(s==k)&~g]
        if len(a) and len(b): w=len(a)*len(b)/(len(a)+len(b)); n+=w; v+=w*auc(a,b)
    return v/n if n else np.nan
def boot(z,fn,n=1000):
    rng=np.random.RandomState(0); ix=[v for v in z.reset_index(drop=True).groupby('page').indices.values()]; return np.nanpercentile([fn(z.iloc[np.concatenate([ix[k] for k in rng.randint(len(ix),size=len(ix))])]) for _ in range(n)],[2.5,97.5])
HI=['Bulge','White','CafeWall','Ouchi']; LO=['SizeLength','Hering','Poggendorff','Zollner','GlareGrid']
A=np.c_[np.ones(len(d)),d.f,d.f**2,d.w.clip(0,3),d.w.clip(0,3)**2,d.f*d.w.clip(0,3)]; d['res']=d.inv-A@np.linalg.lstsq(A,d.inv,rcond=None)[0]; print('f,w が説明する inv の分散',round(1-d.res.var()/d.inv.var(),3))
print(d.groupby('fam').agg(n=('f','size'),f=('f','median'),w=('w','median'),line=('f',lambda v:(v<.25).mean()),fill=('f',lambda v:(v>.35).mean()),inv=('inv','mean'),res=('res','mean')).sort_values('res').round(2).to_string())
for nm,h,l in(('問1',HI,LO),('問2 カフェ対ツェルナー・フレーザー',['CafeWall'],['Zollner','FraserSpiralTilt'])):
    z=d[d.fam.isin(h+l)].copy(); z['g']=z.fam.isin(h); fn=lambda q:strat(None,q.inv.values,q.g.values,q.s.values)
    raw=auc(z.inv[z.g],z.inv[~z.g]); c=boot(z,fn); sh=z.groupby('s').g.agg(['sum','size']); sh['lo']=sh['size']-sh['sum']; ok=sh[(sh['sum']>0)&(sh.lo>0)]
    print('\n##',nm,len(z),'生AUC',round(raw,3),'層別AUC',round(fn(z),3),c.round(3)); print('  北岡',round(fn(z[z.K==1]),3),boot(z[z.K==1],fn,300).round(2),'非北岡',round(fn(z[z.K==0]),3),boot(z[z.K==0],fn,300).round(2),' 半分',[round(fn(z[z.half==k]),3) for k in(0,1)])
    t=[]
    for k in ok.index: q=z[z.s==k]; t.append((k,int(ok['sum'][k]),int(ok.lo[k]),round(auc(q.inv[q.g],q.inv[~q.g]),2)))
    print('  層(番号,高,低,AUC)',t)
    for lab,q in(('塗り f>.35',z[z.f>.35]),('線 f<.25',z[z.f<.25])): print('  ',lab,q.g.sum(),(~q.g).sum(),round(auc(q.inv[q.g],q.inv[~q.g]),3) if q.g.sum()>4 and (~q.g).sum()>4 else '-',q.fam.value_counts().to_dict())
    print('   残差AUC',round(auc(z.res[z.g],z.res[~z.g]),3),' f だけで族を当てる AUC',round(auc(z.f[z.g],z.f[~z.g]),3))
    # ---- 計画の外(結果を見たあと): くり返しやすさの差を除く。dPol=明暗そのままの一致-反転の一致(小さいほど反転に強い)、Ip>=.9 の絵だけ
    print('  [計画外] dPol の層別AUC(反転に強い向き)',round(strat(None,-z.dPol.values,z.g.values,z.s.values),3),' Ip>=.9 だけの inv',round(fn(z[z.Ip>=.9]),3),(z.g&(z.Ip>=.9)).sum(),(~z.g&(z.Ip>=.9)).sum(),' 名前のうち1族ずつ除いた最小',min(round(fn(z[z.fam!=k]),3) for k in z.fam.unique() if z[z.fam!=k].g.nunique()==2) if nm=='問1' else '')
