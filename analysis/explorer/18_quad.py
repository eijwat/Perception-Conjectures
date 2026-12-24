"""色の直角成分の符号: 族ごとの P(正) (|直角成分|>.2 のもの), ページ束ね"""
import glob
from common import *
F=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(OUT+'biph_*.csv'))]); m=load_meta(); m['i']=np.arange(len(m)); d=m.merge(F,on='i'); d=d[(d.frames<=1)].copy(); d['page']=d.page.fillna(d.picture).astype(str); rng=np.random.RandomState(0)
for c in('b','a'):
    for s in ['PDI','FloatingMotion','ColourAssim','Munker','GlareGrid','FraserSpiralTilt','Impossible','otherill','not']:
        x=d[d.grp=='not'] if s=='not' else d[(d.grp=='illusion')&(~d.fam.isin(['PDI']))] if s=='otherill' else d[(d.grp=='illusion')&(d.fam==s)]
        for K in(0,1):
            y=x[(x.K==K)&x[c+'qu48'].notna()]; z=y[y[c+'qu48'].abs()>.2]
            if len(z)<5: print(c,s,K,len(y),len(z)); continue
            g=z.assign(p=z[c+'qu48']>0).groupby('page').p.agg(['sum','count']).values; b=[(lambda q:q[:,0].sum()/q[:,1].sum())(g[rng.randint(len(g),size=len(g))]) for _ in range(500)]
            print(c,s.ljust(16),'K' if K else 'n',f'色つき{len(y)} |qu|>.2: {len(z)} ({len(z)/len(y):.2f}) ページ{len(g)} P(正)={g[:,0].sum()/g[:,1].sum():.2f} [{np.percentile(b,2.5):.2f},{np.percentile(b,97.5):.2f}]', 'half', *[round((z[z.half==h][c+"qu48"]>0).mean(),2) for h in(0,1)])
z=d[(d.fam=='PDI')&(d.bqu48<-.2)]; z.sort_values('bqu48')[['i','bqu48','aqu48','name','title']].to_csv(OUT+'pdi_quad_exceptions.csv',index=False); print(len(z)); print(z.sort_values('bqu48').i.head(30).tolist())
