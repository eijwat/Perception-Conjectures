"""向きの左右(キラリティ)、光の向き、対称と白黒反転対称、年ごとの変化、族どうしの近さ"""
import importlib,sys
from common import *
F=importlib.import_module('10_families'); from scipy import stats
d=F.data(); il=d[d.grp=='illusion']; rng=np.random.RandomState(0)
def cb(x,f,fn=np.mean,n=1000):
    g=[v.values for _,v in x.groupby('page')[f]]; b=[fn(np.concatenate([g[k] for k in rng.randint(len(g),size=len(g))])) for _ in range(n)] if len(g)>4 else [np.nan]
    return fn(x[f].values),np.percentile(b,2.5),np.percentile(b,97.5),len(g)
big=[f for f in il.fam.value_counts().index if f not in('','other') and (il.fam==f).sum()>=40]
if 'chir' in sys.argv:
    print('== 符号の偏り: P(正) と95%区間 [ページ束ね]  sk_ang>0=時計回りに進むとき急に明るくなる')
    for f,th in(('sk_ang',.5),('chir',.1),('sk_x',.3),('sk_y',.3)):
        for s in big+['ALL','not']:
            for K in(0,1):
                x=il if s=='ALL' else d[d.grp=='not'] if s=='not' else il[il.fam==s]; x=x[(x.K==K)&(x[f].abs()>th)].copy(); 
                if len(x)<30: continue
                x['pos']=(x[f]>0)*1.; m,lo,hi,n=cb(x,'pos'); print(f,s,'K' if K else 'nonK',len(x),n,f'{m:.3f} [{lo:.3f},{hi:.3f}]','*' if lo>.5 or hi<.5 else '')
if 'light' in sys.argv:
    print('== 明るさと位置の相関 (rLy<0=上が明るい, rLx<0=左が明るい)')
    for s in big+['ALL','not','trick']:
        x=il if s=='ALL' else d[d.grp==s] if s in('not','trick') else il[il.fam==s]
        print(s.ljust(18),*[f'{f}{K}: {cb(x[x.K==K],f,np.nanmean,300)[0]:+.3f} [{cb(x[x.K==K],f,np.nanmean,300)[1]:+.3f},{cb(x[x.K==K],f,np.nanmean,300)[2]:+.3f}] n={(x.K==K).sum()} ' for f in('rLy','rLx') for K in(0,1) if (x.K==K).sum()>14])
if 'sym' in sys.argv:
    print('== 対称 >.9 と 反転対称 <-.6 の割合')
    for s in big+['not','trick']:
        x=d[d.grp==s] if s in('not','trick') else il[il.fam==s]
        print(s.ljust(18),len(x),*[f'{f[4:]}:{(x[f]>.9).mean():.2f}/{(x[f]<-.6).mean():.3f}' for f in('sym_LR','sym_UD','sym_R180','sym_R90')], f"half_tr<-.6:{(x.half_tr<-.6).mean():.3f} half_mi<-.6:{(x.half_mi<-.6).mean():.3f}")
if 'near' in sys.argv:
    from sklearn.preprocessing import StandardScaler; from sklearn.linear_model import LogisticRegression
    fe=[f for f in F.FE if f not in('bgL','aspect','rLa','rLb','rab','hue1','hue2','equil','gcos_La','gcos_Lb')]; Z=il[il.fam.isin(big)].copy(); A=Z[fe].fillna(Z[fe].median()).rank(pct=True).values
    M=[]
    for w in((Z.half==0),(Z.half==1),(Z.K==0),(Z.K==1)):
        M.append(np.array([A[(w&(Z.fam==f)).values].mean(0) if (w&(Z.fam==f)).sum()>7 else np.full(len(fe),np.nan) for f in big]))
    D=[np.sqrt(((m[:,None]-m[None])**2).mean(-1)) for m in M]; iu=np.triu_indices(len(big),1)
    print('距離行列の再現: half',stats.spearmanr(D[0][iu],D[1][iu])[0],' K-nonK',stats.spearmanr(D[2][iu],D[3][iu],nan_policy='omit')[0])
    D0=(D[0]+D[1])/2; o=np.argsort(D0[iu]); print('近い対:'); 
    for k in o[:25]: a,b=iu[0][k],iu[1][k]; print(big[a],big[b],round(D[0][a,b],3),round(D[1][a,b],3),round(D[2][a,b],3),round(D[3][a,b],3))
if 'year' in sys.argv:
    print('== 年との順位相関 (北岡サイト, 族ごと)')
    R=[]
    for s in ['PDI','CafeWall','FraserSpiralTilt','Bulge','Ouchi','Munker','ColourAssim','ColourConstancy','ALL']:
        x=il[(il.K==1)&il.year.between(1998,2026)&(il.sources=='kitaoka')]; x=x if s=='ALL' else x[x.fam==s]
        if len(x)<60: continue
        for f in F.FE:
            v=[]; 
            for h in(0,1): y=x[(x.half==h)&x[f].notna()]; v.append(stats.spearmanr(y.year,y[f])[0] if len(y)>25 else np.nan)
            g=x.groupby('page').agg(a=('year','median'),b=(f,'median')).dropna(); r,p=stats.spearmanr(g.a,g.b); R.append((s,f,len(x),len(g),r,p,*v))
    R=pd.DataFrame(R,columns='fam feat n pages rho p h0 h1'.split()); R['bonf']=R.p*len(R); R.round(4).to_csv(HERE+'year_trend.csv',index=False); print(R[(R.bonf<.05)&(np.sign(R.h0)==np.sign(R.h1))].sort_values('p').round(3).to_string())
