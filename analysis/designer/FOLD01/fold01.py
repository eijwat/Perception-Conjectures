"""FOLD01 の計算。PLAN.md のとおり。python fold01.py {foster|nevala|iset|summary}"""
import os,sys,re,glob; os.environ['OMP_NUM_THREADS']='2'
import numpy as np,pandas as pd,scipy.io as sio
R='/home/deephp/Claude/Perception-Conjectures/'; H=R+'data/literature/hyperspec/'; O=R+'analysis/designer/FOLD01/'
T=np.nan_to_num(np.genfromtxt(R+'analysis/critic/fold/cones2deg.csv',delimiter=',',skip_header=1))
def cones(wl,lobe=True):
    nm=T[:,0]; C=T[:,1:4].copy()
    if not lobe: r=C[:,0]/C[:,1]; s=nm<520; k=np.argmin(np.where(s,r,9)); C[:k,0]=r[k]*C[:k,1]
    return np.stack([np.interp(wl,nm,C[:,j],right=0) for j in range(3)],1)   # L,M,S
FN=[2,3,4,5,7,9,10,11,12,13,14,15,16,26,27,28,29,37,38,41,42,43,44,46,47,48]
def orient(v): v=v/np.linalg.norm(v); return v if v[0]>v[1] else -v
def axes(M):
    w,V=np.linalg.eigh(M); Z=V@np.diag(np.clip(w,1e-15,None)**-.5)@V.T; return orient(V[:,0]),orient(Z[0]-Z[1])
def vals(X,kind):
    if kind=='log': Y=np.log(X); return Y-Y.mean(0)
    Y=X/X.mean(0); return Y-Y.mean(0) if kind=='raw' else Y
def one(src,name,nat,cube,wl):
    """cube: (点,波長) か (縦,横,波長)、エネルギー"""
    rows=[]
    for lobe in(True,False):
        C=cones(wl,lobe)
        for bl in((1,4) if cube.ndim==3 else(1,)):
            q=cube@C
            if bl>1: h,w=q.shape[0]//bl*bl,q.shape[1]//bl*bl; q=q[:h,:w].reshape(h//bl,bl,w//bl,bl,3).mean((1,3))
            X=q.reshape(-1,3); X=X[np.isfinite(X).all(1)]; ok=(X>1e-3*X.mean(0)).all(1)&(X>0).all(1); drop=1-ok.mean(); X=X[ok]
            for kind in('log','raw','nomean'):
                Y=vals(X,kind); M=Y.T@Y/len(Y); a,z=axes(M); d=np.sqrt(np.diag(M)); r=M/np.outer(d,d); sm,ml,sl=r[2,1],r[1,0],r[2,0]
                rows.append(dict(src=src,name=name,nat=nat,lobe=lobe,bl=bl,kind=kind,drop=drop,n=len(X),L=a[0],M=a[1],S=a[2],zL=z[0],zM=z[1],zS=z[2],rSM=sm,rML=ml,rSL=sl,**{f'c{i}{j}':M[i,j] for i in range(3) for j in range(i,3)},tp=bool(sm*ml>sl and sm>ml*sl and ml>sm*sl and sl>0)))
    return rows
def foster():
    il=sio.loadmat(H+'foster50/mat/illum_6500.mat')['illum_6500'].ravel(); wl=np.arange(400,721,10.); o=[]
    for i in range(1,51): c=sio.loadmat(H+f'foster50/mat/hsi_{i}.mat')['hsi'][3:-3,3:-3]; o+=one('甲',f'hsi_{i}',i in FN,c*il,wl)
    return o
def nevala():
    o=[]; wl=np.arange(400,721)+.5
    for f in sorted(glob.glob(H+'nevala/alldata_formatted_*.txt')):
        n=re.search('formatted_(.*).txt',f)[1]; x=np.array([[float(z or 'nan') for z in l.split(',')] for l in re.split(r'[\r\n]+',open(f).read().strip())])
        if n=='cactus': x=np.where(np.isfinite(x),10.**x,0.)   # この1枚だけ常用対数で記録されている
        o+=one('丙',n,n in('Forest1','Forest2','Forest3','cactus','Pond'),x[200:521].T,wl)
    return o
def iset():
    o=[]
    for n in('SanFrancisco','StanfordDish','StanfordTower','StanfordMemorial'):
        m=sio.loadmat(H+f'iset/mat/{n}.mat',squeeze_me=True); b=m['basis'].item(); B_,wl=np.asarray(b[0],float),np.asarray(b[1],float).ravel(); c=m['mcCOEF'][3:-3,3:-3]; k=max(1,round(c.shape[1]/300)); h,w=c.shape[0]//k*k,c.shape[1]//k*k; c=c[:h,:w].reshape(h//k,k,w//k,k,-1).mean((1,3))
        g=wl<=720; q=(c@B_.T+m['imgMean'])[...,g]/wl[g]; o+=one('乙',n,n!='StanfordMemorial',q/q.mean(),wl[g])
    return o
def ci(v,s=0): r=np.random.RandomState(s); b=v[r.randint(len(v),size=(10000,len(v)))].mean(1); return v.mean(),*np.percentile(b,[2.5,97.5]),(v>0).sum(),len(v)
def summary():
    D=pd.concat([pd.read_csv(O+f'part_{k}.csv') for k in('foster','iset','nevala')]); D.to_csv(O+'all.csv',index=False); f=lambda v:'平均 %+.4f [%+.4f, %+.4f] 正 %d/%d'%ci(np.asarray(v))
    A=D[(D.kind=='log')&D.lobe&(D.bl==1)]; P=A[A.nat]; r=ci(P.S.values); print('■主 ',f(P.S),' 判定:','残る' if r[1]>0 else '終わり')
    print('  軸の平均 L,M,S',P[['L','M','S']].mean().round(3).tolist(),' LとMが逆符号',(P.L*P.M<0).sum(),'/',len(P),' 中央値',P.S.median().round(4),' S/L の大きさ',(P.S.abs()/P.L.abs()).median().round(3))
    for s,g in P.groupby('src'): print('  出どころ',s,f(g.S))
    print('  出どころを同じ重みで平均',round(P.groupby('src').S.mean().mean(),4),' サボテンを除く',f(P[P.name!='cactus'].S))
    print('■全部の条件')
    for (k,l,b),g in D.groupby(['kind','lobe','bl']):
        for nm,h in(('自然',g[g.nat]),('屋外全部',g)): print(f'  {k:6s} 盛り上がり{"あり" if l else "なし"} 平均{b}x{b} {nm:5s} 主成分 {f(h.S)} | 白色化 {f(h.zS)}')
    print('■まとめた共分散からの軸')
    for (k,l),g in D[(D.bl==1)&D.nat].groupby(['kind','lobe']):
        c=g[[f'c{i}{j}' for i in range(3) for j in range(i,3)]].mean().values; M=np.zeros((3,3)); M[np.triu_indices(3)]=c; M=M+M.T-np.diag(np.diag(M)); a,z=axes(M); print(' ',k,'盛り上がり',l,'主成分 L,M,S',a.round(3),'白色化',z.round(3))
    print('■相関の表と条件(盛り上がりあり、自然、1x1)')
    for k,g in D[(D.bl==1)&D.nat&D.lobe].groupby('kind'):
        m=np.sign(g.L)*np.sign(g.S)>0; pm=(g.S>0)&(g.M<0)&(g.L>0); tp=g.tp.astype(bool); print(' ',k,'相関の中央 SM %.3f ML %.3f SL %.3f'%tuple(g[['rSM','rML','rSL']].median()),'全正の条件',tp.sum(),'/',len(g),' うち+−+',(tp&pm).sum(),' 条件なしで+−+',(~tp&pm).sum(),'/',(~tp).sum(),' rSM>rSL',(g.rSM>g.rSL).sum(),' rSM>rSL と S>0 の一致',((g.rSM>g.rSL)==(g.S>0)).sum())
    print('■捨てた割合が3割を超えた写真',A[A['drop']>.3].name.tolist(),' 最大',A['drop'].max().round(3)); print('■主の写真ごと'); print(P[['src','name','L','M','S','rSM','rML','rSL']].round(3).to_string(index=False))
if __name__=='__main__':
    if sys.argv[1]=='summary': summary(); sys.exit()
    os.nice(10); k=sys.argv[1]; D=pd.DataFrame(globals()[k]()); D.to_csv(O+f'part_{k}.csv',index=False); print(k,D.name.nunique(),'枚 捨てた割合の最大',D['drop'].max().round(3))
