"""族ごとの特徴: 発見用ページで選び、確認用ページで確かめる。効果量は AUC (0.5=差なし)、区間はページ単位ブートストラップ。"""
from common import *
import glob
from scipy.stats import rankdata, norm as N
def data():
    F=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(OUT+'feat_*.csv'))]); m=load_meta(); m['i']=np.arange(len(m)); d=m.merge(F,on='i')
    d=d[(d.frames.fillna(1)<=1)&d.Lsd.notna()&(d.Lsd>1)].copy()
    d['aspect']=np.log2(d.W/d.H); d['xsk_loc']=d.sk_loc-d.S_sk_loc; d['xopp10']=d.opp10-d.S_opp10; d['xopp4']=d.opp4-d.S_opp4
    d['asign_ang']=d.sk_ang.abs(); d['asign_rad']=d.sk_rad.abs(); d['achir']=d.chir.abs(); d['card']=d.pw_vert+d.pw_horz; d['obl']=d.pw_d45+d.pw_d135; d['VmH']=d.pw_vert-d.pw_horz
    D=d[[f'd{k}' for k in range(36)]].values; c=np.arange(-87.5,90,5); ang=abs(c); d['loc_glob_med']=[np.interp(.5,np.cumsum(np.r_[0,[r[ang==a].sum() for a in np.unique(ang)]]),np.arange(0,95,5)) if np.isfinite(r).all() else np.nan for r in D]
    d['page']=d.page.fillna(d.picture).astype(str)
    # commons/openverse は1枚1ページ。同じ作者の連作が残るため、標本数は「ページ」数と考える
    return d
FE='bg_uniform bgL Lmean Lsd Lskew Yskew f_blk f_wht f_mid nlev ncol_eff chroma rLa rLb rab hue1 hue2 equil gcos_La gcos_Lb slope specpk card obl VmH ori_ent sk_ang sk_rad sk_x sk_y sk_loc xsk_loc opp4 opp10 xopp4 xopp10 asign_ang asign_rad chir achir loc_glob_med sym_LR sym_UD sym_R180 sym_R90 half_tr half_mi ac_pk ac_n ang_share ang_m rLy rLx curv_abs curv_sgn edge_kurt edge_dens aspect'.split()
def auc(x,y):
    x=x[np.isfinite(x)];y=y[np.isfinite(y)]
    if len(x)<8 or len(y)<8: return np.nan
    r=rankdata(np.r_[x,y]); return (r[:len(x)].sum()-len(x)*(len(x)+1)/2)/(len(x)*len(y))
def boot(a,b,f,n=200,seed=0):
    """ページ単位ブートストラップ。a,b: DataFrame"""
    rng=np.random.RandomState(seed); ga=[g[f].values for _,g in a.groupby('page')]; gb=[g[f].values for _,g in b.groupby('page')]
    if len(ga)<5 or len(gb)<5: return np.nan,np.nan,np.nan
    v=[auc(np.concatenate([ga[k] for k in rng.randint(len(ga),size=len(ga))]),np.concatenate([gb[k] for k in rng.randint(len(gb),size=len(gb))])) for _ in range(n)]
    return np.nanpercentile(v,2.5),np.nanpercentile(v,97.5),np.nanstd(v)
if __name__=='__main__':
    import warnings,sys; warnings.filterwarnings('ignore'); from multiprocessing import Pool
    d=data(); print(len(d)); il=d[d.grp=='illusion']; R=[]
    fams=[f for f in il.fam.unique() if f and f!='other' and (il.fam==f).sum()>=40]
    def one(F):
        out=[]; A=il[il.fam==F]; B=il[(il.fam!=F)]
        for f in FE:
            # 比較は同じ掲載元(K)どうし: 北岡サイト内と、それ以外
            r=dict(fam=F,feat=f)
            for h in(0,1): r[f'auc_h{h}']=auc(A[A.half==h][f].values,B[B.half==h][f].values)
            for k in(0,1): r[f'auc_K{k}']=auc(A[A.K==k][f].values,B[B.K==k][f].values); r[f'n_K{k}']=int((A.K==k).sum())
            r['lo'],r['hi'],se=boot(A[A.half==1],B[B.half==1],f,100); r['p']=2*N.sf(abs(r['auc_h1']-.5)/se) if se else np.nan
            out.append(r)
        return out
    import multiprocessing as mp
    with mp.get_context('fork').Pool(2) as P: R=sum(P.map(one,fams,chunksize=1),[])
    R=pd.DataFrame(R); p=R.p.fillna(1).values; o=np.argsort(p); q=np.minimum.accumulate((p[o]*len(p)/np.arange(1,len(p)+1))[::-1])[::-1]; R.loc[R.index[o],'q']=q
    s=np.sign(R.auc_h0-.5); R['robust']=(abs(R.auc_h0-.5)>.15)&(R.q<.01)&(s==np.sign(R.auc_h1-.5))&(abs(R.auc_h1-.5)>.1)&((s==np.sign(R.auc_K0-.5))&(s==np.sign(R.auc_K1-.5)))
    R.round(4).to_csv(HERE+'family_features.csv',index=False); print(len(R),'tests',R.robust.sum(),'robust')
    for F,g in R[R.robust].groupby('fam'):
        g=g.assign(e=abs(g.auc_h1-.5)).sort_values('e',ascending=False).head(12); print(F,int(g.n_K0.iloc[0]),int(g.n_K1.iloc[0]),' '.join(f'{a}:{b:.2f}({x:.2f}/{y:.2f})' for a,b,x,y in zip(g.feat,g.auc_h1,g.auc_K0,g.auc_K1)))
