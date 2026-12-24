"""G01: 錯視の強さの段階ごとに、つり合う差(対数の大きさ)を速さ別に求め、図の幾何から決まる「全体の広がり」の差と比べる。探索的。
幾何は Pyllusion の公開コードの式による。プロジェクトの根で実行。"""
import sys,importlib,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
from multiprocessing import Pool
from scipy.optimize import minimize
from scipy.special import ndtr
sys.path[:0]=['analysis','analysis/explorer','candidates/calc']; import g01_fine as F; L=F.L
rad=np.deg2rad
def ext(ill,s):      # 広がりの差(+ = 錯視と同じ向き)、対数の長さ
    s=np.abs(s)
    if ill.startswith('Vert'): return -np.log(np.cos(rad(s)))                 # 高さ
    if ill.startswith('M'): return np.log(1+np.sin(rad(s)))                   # 矢羽の先から先まで
    if ill=='Delboeuf': return -.5*np.log(1+s)                                # 外側の円の直径
    if ill=='Ebbinghaus': k=np.sqrt(1+s/2); return -np.log((1+.08+2*k)/(1+.08+2/k))  # 外側の円の外縁から外縁まで
    return 0*s
def size(ill,d): return .5*np.log(1+d) if ill in('Delboeuf','Ebbinghaus') else np.log(1+d)
def fit(x,sg,k,ok,K):
    def nll(p):
        a=np.exp(p[0]); l=.5/(1+np.exp(-p[1])); m=np.r_[0,p[2:]]; P=np.clip(l/2+(1-l)*ndtr(a*(x-sg*m[k])),1e-6,1-1e-6); return -(ok[0]*np.log(P)+(ok[1]-ok[0])*np.log(1-P)).sum()+.02*(p[1]+3)**2
    r=minimize(nll,np.r_[2,-3,np.zeros(K-1)],method='L-BFGS-B'); return r.x[2:]
def job(t):
    n,ill,g=t; raw_s=g.s.abs(); d0=g.d.abs(); g=g.assign(rs=g.s,rd=d0); g=F.prep(g); g['x']=size(ill,g.rd)
    lv=np.unique(g.rs.abs().round(3)); 
    if len(lv)>10: e=np.unique(np.quantile(g.rs.abs()[g.rs!=0],np.linspace(0,1,8))); g['k']=np.where(g.rs==0,0,1+np.clip(np.searchsorted(e,g.rs.abs(),'right')-1,0,6))
    else: g['k']=np.searchsorted(lv,g.rs.abs().round(3))
    K=g.k.max()+1; S=g.groupby('k').rs.apply(lambda z:z.abs().mean()).values[1:]; R=[]
    for a,b in((0,.05),(.05,.2),(.2,.4),(.4,.6),(.6,.8),(.8,1)):
        y=g[(g.r>a)&(g.r<=b)]; c=y.assign(sg=np.sign(y.rs),x=y.x.round(3)).groupby(['x','sg','k'],as_index=False).agg(o=('ok','sum'),n=('ok','size')); R.append(fit(c.x.values,c.sg.values,c.k.values,(c.o.values,c.n.values),K))
    return n,ill,S,np.array(R),ext(ill,S)
if __name__=='__main__':
    v,c=L.val(),L.com(); T=[('val',i,g) for i,g in v.groupby('ill') if i in('Delboeuf','Ebbinghaus','Müller-Lyer','Vertical-Horizontal','Ponzo')]; c=c[~c.Dataset.str.contains('alid')]; T+=[(str(d)[12:15],i,g) for (d,i),g in c.groupby(['Dataset','ill']) if g.P.nunique()>=90]
    np.set_printoptions(linewidth=170,suppress=True)
    with Pool(4) as P:
        for n,ill,S,R,E in P.imap(job,T):
            D=R[1]-R[4]; f=lambda u:(u@D)/(u@u); r2=lambda u:1-((D-f(u)*u)**2).sum()/(D**2).sum()
            print(f'## {n} {ill}\n 強さ {S.round(1)}\n 広がり {E.round(3)}\n'+'\n'.join(f'  {q:8s}{r.round(3)}' for q,r in zip(('0-5%','5-20%','20-40','40-60','60-80','80-100'),R)))
            print('  差(5-20%−60-80%)',D.round(3),' 当てはまり(原点を通る1係数の決定係数): 広がり %.3f(w=%.2f) 強さに比例 %.3f 遅い曲線に比例 %.3f(倍率%.2f)'%(r2(E) if E.any() else np.nan,f(E) if E.any() else np.nan,r2(S),r2(R[4]),f(R[4])))
