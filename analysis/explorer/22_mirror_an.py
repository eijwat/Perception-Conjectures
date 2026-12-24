"""21 の集計。dRM=180度回転での一致-いちばん良い鏡での一致(+なら「回転は残り鏡は破れる」)、inv=明暗反転での一致、dPol=明暗そのまま-反転"""
import glob,sys
from common import *
m=load_meta(); m['i']=np.arange(len(m)); rng=np.random.RandomState(0); o={}
def ci(x,f,n=500):
    g=x.groupby('page')[f].agg(['sum','count']).values; b=[(lambda q:q[:,0].sum()/q[:,1].sum())(g[rng.randint(len(g),size=len(g))]) for _ in range(n)]; return x[f].mean(),*np.percentile(b,[2.5,97.5])
def load(st): 
    F=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(OUT+f'mir{st}_*.csv'))]); d=m.merge(F,on='i'); d=d[(d.frames<=1)&d.dRM.notna()].copy(); d['page']=d.page.fillna(d.picture).astype(str); d['fam']=np.where(d.grp=='not','not',d.fam); d['chi']=(d.dRM>.15)*1.; d['inv9']=(d.inv>.9)*1.; return d
R=[]
for st in(2,1,3):
    if not glob.glob(OUT+f'mir{st}_*.csv'): continue
    d=load(st)
    for f,x in d.groupby('fam'):
        if len(x)<12: continue
        r=dict(step=st,fam=f,n=len(x),pages=x.page.nunique(),nK0=int((x.K==0).sum()))
        for c in('dRM','chi','inv','inv9','dPol'):
            v=ci(x,c); r[c]=v[0]; r[c+'_ci']=f'[{v[1]:+.2f},{v[2]:+.2f}]'
            if c!='inv9': r[c+'_h']='/'.join(f'{x[x.half==h][c].mean():+.2f}' for h in(0,1)); r[c+'_K']='/'.join(f'{x[x.K==h][c].mean():+.2f}' if (x.K==h).sum()>=6 else '-' for h in(0,1))
        R.append(r)
R=pd.DataFrame(R); R.round(3).to_csv(HERE+'mirror_all_by_family.csv',index=False)
a=R[R.step==2]
print(a.sort_values('dRM',ascending=False)[['fam','n','pages','nK0','dRM','dRM_ci','dRM_h','dRM_K','chi','chi_ci','chi_h','chi_K']].round(2).to_string(index=False)); print(a.sort_values('inv',ascending=False)[['fam','n','inv','inv_ci','inv_h','inv_K','inv9','inv9_ci','dPol','dPol_ci','dPol_K']].round(2).to_string(index=False))
if len(R.step.unique())>1:
    p=R.pivot(index='fam',columns='step',values='dRM'); q=R.pivot(index='fam',columns='step',values='inv'); print('尺度をまたぐ族順位の相関 dRM',p.corr('spearman').round(2).values.tolist(),'inv',q.corr('spearman').round(2).values.tolist()); print(p.sort_values(2).round(2).T.to_string()); print(q.sort_values(2).round(2).T.to_string())
d=load(2)
# 前もって傾き族としたもの vs その他 (判定は発見/確認で)
T=['Zollner','CafeWall','FraserSpiralTilt','TiltOther']; from scipy.stats import rankdata
def auc(a,b): r=rankdata(np.r_[a,b]); return (r[:len(a)].sum()-len(a)*(len(a)+1)/2)/len(a)/len(b)
for h in(0,1): y=d[(d.half==h)&(d.fam!='not')]; print('half',h,'AUC 傾き族 vs 他の錯視(Bulge/Ouchi除く)',round(auc(y[y.fam.isin(T)].dRM,y[~y.fam.isin(T+['Bulge','Ouchi'])].dRM),3),'Bulge',round(auc(y[y.fam=='Bulge'].dRM,y[~y.fam.isin(T+['Bulge','Ouchi'])].dRM),3),'Ouchi',round(auc(y[y.fam=='Ouchi'].dRM,y[~y.fam.isin(T+['Bulge','Ouchi'])].dRM),3))
print('--- 発見半分で族を選び、確認半分で測る (step2, 名前で分かる北岡転載は非北岡から除く)')
nk=set(pd.read_csv(OUT+'nonk_named_kitaoka.csv').picture); d=d[~((d.K==0)&d.picture.isin(nk))]; e=d[(d.fam!='not')]
for c in('inv','dRM','chi'):
    g=e[e.half==0].groupby('fam')[c].agg(['mean','count']); g=g[g['count']>=10]['mean'].sort_values(); lo,hi=list(g.index[:5]),list(g.index[-5:]); print(c,'上位',hi,'下位',lo)
    for nm,y in(('確認半分 全部',e[e.half==1]),('確認半分 北岡',e[(e.half==1)&(e.K==1)]),('確認半分 非北岡',e[(e.half==1)&(e.K==0)])):
        a,b=y[y.fam.isin(hi)],y[y.fam.isin(lo)]; x,z=ci(a,c),ci(b,c); print('  ',nm,f'上位 {x[0]:.2f}[{x[1]:.2f},{x[2]:.2f}] n={len(a)}/{a.page.nunique()}頁  下位 {z[0]:.2f}[{z[1]:.2f},{z[2]:.2f}] n={len(b)}/{b.page.nunique()}頁  AUC {auc(a[c],b[c]):.2f}')
for h in(0,1):
    y=e[e.half==h]; q=[y[y.fam==f].inv for f in('CafeWall','Zollner','FraserSpiralTilt')]; print('half',h,'カフェウォール vs ツェルナー/フレーザー AUC inv',round(auc(q[0],q[1]),2),round(auc(q[0],q[2]),2))
# 確認: 半分ごとの族順位
p=e.groupby(['fam','half']).inv.mean().unstack(); print('族順位の一致 half',p.corr('spearman').iloc[0,1].round(2)); p=e.groupby(['fam','K']).inv.agg(['mean','count']).unstack(); ok=(p['count']>=6).all(axis=1); print(' K/nonK',p['mean'][ok].corr('spearman').iloc[0,1].round(2),ok.sum())
