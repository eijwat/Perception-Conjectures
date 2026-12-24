"""【鏡の判定は 21_mirror_all.py で置きかえ済み。運動型・傾き型などの割合は使わない】対称性の選択則: 族ごとに、くり返し模様(Ip>=.8)のうち各対称が「残る/破れる」割合。区間はページ束ねブートストラップ"""
import glob
from common import *
from scipy import stats
F=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(OUT+'symg_*.csv'))]); m=load_meta(); m['i']=np.arange(len(m)); d=m.merge(F,on='i'); d=d[(d.frames<=1)&d.Ip.notna()].copy(); d['page']=d.page.fillna(d.picture).astype(str)
TH=.12
for x in('Im','P1p','P1m','P2p','P2m','Rp','Rm'): d['k_'+x]=(d[x]>=d.Ip-TH)*1.
d['反転あり']=(d[['k_Im','k_P1m','k_P2m','k_Rm']].max(axis=1)); d['鏡あり']=d[['k_P1p','k_P2p']].max(axis=1)
d['運動型']=((d.k_P1p==0)&(d.k_Rp==0))*1.          # 極性ベクトル: 主軸の反転も180度回転も破れる
d['傾き型']=((d.k_P1p==0)&(d.k_P2p==0)&(d.k_Rp==1))*1.   # 擬スカラー: 鏡は両方破れ、180度回転は残る
d['明るさ型']=((d['反転あり']==0)&(d.k_P1p==1))*1.    # スカラー: 明暗反転だけ破れる
d['全部残る']=((d['反転あり']==1)&(d.k_P1p==1)&(d.k_P2p==1)&(d.k_Rp==1))*1.
rng=np.random.RandomState(0)
def ci(x,f,n=400):
    g=x.groupby('page')[f].agg(['sum','count']).values; b=[(lambda q:q[:,0].sum()/q[:,1].sum())(g[rng.randint(len(g),size=len(g))]) for _ in range(n)]; return x[f].mean(),*np.percentile(b,[2.5,97.5])
C=['運動型','傾き型','明るさ型','全部残る','反転あり','鏡あり','k_Im','k_P1p','k_P1m','k_P2p','k_Rp','k_Rm']
R=[]
fam=[f for f in d[d.grp=='illusion'].fam.value_counts().index if f not in('','other')]
for s in ['not']+fam:
    x0=d[(d.grp=='not')] if s=='not' else d[(d.grp=='illusion')&(d.fam==s)]; x=x0[x0.Ip>=.8]
    if len(x)<15: continue
    r=dict(fam=s,n_all=len(x0),n=len(x),pages=x.page.nunique())
    for c in C:
        v=ci(x,c); r[c]=v[0]; r[c+'_lo']=v[1]; r[c+'_hi']=v[2]
        for h in(0,1): r[f'{c}_h{h}']=x[x.half==h][c].mean()
        for k in(0,1): r[f'{c}_K{k}']=x[x.K==k][c].mean() if (x.K==k).sum()>=8 else np.nan
    r['nK0']=(x.K==0).sum(); R.append(r)
R=pd.DataFrame(R); R.round(3).to_csv(HERE+'symmetry_by_family.csv',index=False)
print(R[['fam','n_all','n','pages','nK0']+C].round(2).to_string())
for c in C[:4]+['反転あり']:
    print(c); print(' '.join(f"{a}={b:.2f}[{l:.2f},{h:.2f}] h{x:.2f}/{y:.2f} K0/1 {u:.2f}/{v:.2f};" for a,b,l,h,x,y,u,v in R.sort_values(c,ascending=False)[['fam',c,c+'_lo',c+'_hi',c+'_h0',c+'_h1',c+'_K0',c+'_K1']].head(9).values))
# ---- しきい値を使わない版: 同じ絵の中での差(絵の複雑さが打ち消される)。Ip>=.6
d['DT']=d.Rp-d[['P1p','P2p']].max(axis=1)   # +: 鏡に写すと合わないが180度回転では合う(傾きの擬スカラー)
d['DM']=d.P2p-d[['P1p','Rp']].max(axis=1)   # +: 主軸の向きだけが破れる(運動の極性ベクトル)
d['DL']=d[['P1p','P2p','Rp']].max(axis=1)-d[['Im','P1m','P2m','Rm']].max(axis=1)  # +: 明暗反転だけが破れる(スカラー)
S=[]
for s in ['not']+fam:
    x0=d[(d.grp=='not')] if s=='not' else d[(d.grp=='illusion')&(d.fam==s)]
    for K in(-1,0,1):
        x=x0[(x0.Ip>=.6)&((x0.K==K)|(K<0))]
        if len(x)<15 or x.page.nunique()<8: continue
        r=dict(fam=s,K={-1:'all',0:'nonK',1:'K'}[K],n=len(x),pages=x.page.nunique())
        for c in('DT','DM','DL','inv'): v=ci(x,c); r[c]=round(v[0],3); r[c+'_ci']=f'[{v[1]:+.3f},{v[2]:+.3f}]'; r[c+'_h']='/'.join(f'{x[x.half==h][c].mean():+.2f}' for h in(0,1))
        S.append(r)
S=pd.DataFrame(S); S.to_csv(HERE+'symmetry_contrasts.csv',index=False)
for c in('DT','DM','DL','inv'): print('\n==',c); print(S[S.K=='all'].sort_values(c,ascending=False)[['fam','n','pages',c,c+'_ci',c+'_h']].to_string(index=False)); print('  K / nonK:', '; '.join(f"{f} {a:+.2f}/{b:+.2f}" for f,a,b in S.pivot(index='fam',columns='K',values=c)[['K','nonK']].dropna().itertuples()))
