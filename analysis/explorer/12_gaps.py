"""特徴空間の空き地: 14個の二値の性質の対について、錯視画像での 観測/期待 と、錯視でない絵での同じ比を比べる。"""
import importlib
from common import *
F=importlib.import_module('10_families')
from scipy.stats import norm as N
def props(d):
    D=d[[f'd{k}' for k in range(36)]].values; ang=abs(np.arange(-87.5,90,5))
    P=pd.DataFrame(index=d.index)
    P['のこぎり状の段差']=d.sk_loc-d.S_sk_loc>1.0
    P['等輝度に近い色の境界']=d.equil.fillna(0)>.3
    P['高い彩度']=d.chroma>30
    P['無彩色']=d.chroma<3
    P['左右対称']=d.sym_LR>.9
    P['180度回転対称']=d.sym_R180>.9
    P['白黒反転の対称']=d[['sym_LR','sym_UD','sym_R180','sym_R90']].min(axis=1)<-.6
    P['局所と大域の向きが5-30度ずれる']=D[:,(ang>5)&(ang<30)].sum(1)>.35
    P['放射・回転状(角周期4以上)']=(d.ang_share>.3)&(d.ang_m>=4)
    P['強いくり返し']=d.ac_pk>.5
    P['尺度間で勾配が逆']=d.xopp10>.0
    P['縦横にそろった向き']=d.card>.7
    P['斜めの向きが多い']=d.obl>.35
    P['暗い背景']=d.bgL<20
    P['中間の灰の背景']=(d.bgL>40)&(d.bgL<70)
    P['左右どちらかへの輝度傾斜']=d.rLx.abs()>.25
    P['上下の輝度傾斜']=d.rLy.abs()>.25
    P['曲がった輪郭']=d.curv_abs>20
    return P
def lr(P,w=None):
    B=P.values.astype(float); n=len(B); O=B.T@B; p=B.mean(0); E=np.outer(p,p)*n; return np.log2((O+.5)/(E+.5)),O,E
if __name__=='__main__':
    d=F.data(); P=props(d); il=(d.grp=='illusion').values; nt=(d.grp=='not').values; print('n',il.sum(),nt.sum()); print(P[il].mean().round(3).to_string())
    c=list(P.columns); R=[]; L,O,E=lr(P[il]); Lc,Oc,Ec=lr(P[nt]); sub={f'h{h}':lr(P[il&(d.half==h).values])[0] for h in(0,1)}|{f'K{k}':lr(P[il&(d.K==k).values])[0] for k in(0,1)}
    rng=np.random.RandomState(0); Q=P[il]; pg=pd.factorize(d.page[il])[0]; npg=pg.max()+1; bs=[]
    for _ in range(300): cw=np.bincount(rng.randint(npg,size=npg),minlength=npg)[pg]; bs.append(lr(Q.iloc[np.repeat(np.arange(len(Q)),cw)])[0])
    sd=np.std(bs,0)
    for a in range(len(c)):
        for b in range(a+1,len(c)): R.append(dict(a=c[a],b=c[b],obs=int(O[a,b]),exp=round(E[a,b],1),lr=L[a,b],se=sd[a,b],lr_not=Lc[a,b],obs_not=int(Oc[a,b]),exp_not=round(Ec[a,b],1),**{k:v[a,b] for k,v in sub.items()}))
    R=pd.DataFrame(R); R['z']=R.lr/R.se; R['p']=2*N.sf(abs(R.z)); R=R.sort_values('lr'); R['bonf']=(R.p*len(R)).clip(upper=1); R.round(3).to_csv(HERE+'feature_gaps.csv',index=False)
    print(R[(R.exp>15)].head(28).round(2).to_string()); print(R.tail(15).round(2).to_string())
