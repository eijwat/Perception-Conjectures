"""C0019 の点検: 公開ずみの人のデータから、R = 人×場所の再現する分散 / 人の分散 を直接計算する。
データ1: Moutsiana et al. 2016 (figshare 1579442)。13人, 4方位 x 3偏心度(1.96, 3.92, 7.84度), 円だけ/デルブーフ, 各2回(200試行)。
(1回目と2回目の間隔は論文の本文を参照)
データ2: Finlayson et al. 2017 (OSF ghxzr)。注意の実験18人(円だけ, 4方位, 別の日2回, 各1000試行)。エビングハウス5人(二つの測り方)。
使い方: python -I c0019_public_data.py <figshareを開いた場所> <OSFを開いた場所>   データは写さず、元の公開場所から取る。
錯視量 = デルブーフの偏り - 円だけの偏り。全員に共通の場所の効果は引く。
偏り: 4択の多項ロジット(各場所の山 -(x-mu)^2 w)を、押し間違い1割と弱い事前分布つきの最尤で当てはめ。著者の方法(当たりの数を最大にする, Nelder-Mead)も併記。
分散は二回の間の共分散で出すので、独立な測定誤差は入らない。区間は人を単位とするブートストラップ。"""
import sys,glob,os
import numpy as np, scipy.io as sio
from scipy.optimize import minimize
from scipy.special import logsumexp
rng=np.random.default_rng(7)
def load(fs,cond=None,rows=None):
    E=[];r=[]
    for f in fs:
        R=sio.loadmat(f,squeeze_me=True,struct_as_record=False)['Results']
        for x in R:
            if cond is not None and x.Condition not in cond: continue
            if np.ndim(x.Response)==0 and 1<=x.Response<=4: E.append(x.Elements); r.append(int(x.Response)-1)
    return np.array(E,float),np.array(r)
def fit(E,r,lam=.1):
    """押し間違いの割合 lam を固定して入れた最尤。遠い値を選んだ少数の試行に引かれないようにする。"""
    ix=np.arange(len(r)); best=None
    def nll(p):
        u=-(E-p[:4])**2*np.exp(p[4:]); q=np.exp(u[ix,r]-logsumexp(u,axis=1))
        return -np.log(lam/4+(1-lam)*q).sum()+(p[:4]**2).sum()/2/.09+((p[4:]-2.5)**2).sum()/2/2.25
    for l0 in(1.5,3.):
        for m in(np.zeros(4),np.array([np.median(E[r==e,e]) if (r==e).any() else 0 for e in range(4)])):
            o=minimize(nll,np.r_[m,np.full(4,l0)],method='L-BFGS-B',bounds=[(-1,1)]*4+[(-1,6)]*4); best=o if best is None or o.fun<best.fun else best
    return best.x[:4]
def author(E,r):
    x0=[]; ok=(E[np.arange(len(r)),r]!=0)
    for e in range(4): x0.append(E[(r==e)&ok,e].mean())
    for e in range(4): x0.append(E[r==e,e].std(ddof=1))
    f=lambda P:np.mean(np.argmax(np.exp(-(E-P[:4])**2/(2*P[4:]**2)),1)!=r)
    return minimize(f,x0,method='Nelder-Mead').x[:4]
def comp(a,b,common=True):
    """a,b: 人 x 場所(1回目, 2回目)。(人の分散, 人x場所の分散)。"""
    n,L=a.shape
    if common: a=a-a.mean(0);b=b-b.mean(0)
    else: a=a-a.mean();b=b-b.mean()
    pa,pb=a.mean(1,keepdims=True),b.mean(1,keepdims=True)
    I=((a-pa)*(b-pb)).sum()/((n-1)*(L-1)); V=(pa*pb).sum()/(n-1)-I/L
    return V,I
def report(name,a,b,B=4000):
    n,L=a.shape; V,I=comp(a,b); ra=np.corrcoef((a-a.mean(0)-(a-a.mean(0)).mean(1,keepdims=True)).ravel(),(b-b.mean(0)-(b-b.mean(0)).mean(1,keepdims=True)).ravel())[0,1]
    bs=[]
    for _ in range(B):
        k=rng.integers(0,n,n); v,i=comp(a[k],b[k]); bs.append((v,i))
    bs=np.array(bs)
    # 比は人の分散が0近くで発散するので、割合 I/(I+V) で区間を出す(R>=1 は 割合>=0.5)。負の推定は0に切る
    fr=np.clip(bs[:,1],0,None)/(np.clip(bs[:,1],0,None)+np.clip(bs[:,0],0,None)+1e-12); lo,hi=np.quantile(fr,[.025,.975])
    f=max(I,0)/(max(I,0)+max(V,0)+1e-12)
    lb=np.corrcoef(a.mean(1),b.mean(1))[0,1]
    print(f'{name:44s} n{n} 人の分散 {V:.4f} 人x場所 {I:.4f} R {I/V if V>0 else np.inf:6.2f} | 場所の割合 {f:.2f}[{lo:.2f},{hi:.2f}] | 二回の一致: 場所の模様 r={ra:.2f}, 人の平均 r={lb:.2f} | 1か所の値どうしの真の相関 {1-f:.2f}',flush=True)
    return V,I
M,O=sys.argv[1:3]
D=os.path.join(M,'Behavioural_Data/Size_Eccentricity_Bias/Results')
ids=sorted({os.path.basename(f).split('_')[0] for f in glob.glob(D+'/*.mat')},key=lambda s:int(s[1:]))
for nm,ff in(('最尤',fit),('著者の方法',author)):
    print('== Moutsiana 2016,',nm)
    T={(k,e,s):np.array([ff(*load([f'{D}/{i}_{k}-{e}_{s}.mat'])) for i in ids]) for k in('Size','DelS') for e in(1,2,4) for s in(1,2)}
    for e,d in((1,1.96),(2,3.92),(4,7.84)):
        report(f'円だけ {d}度',T['Size',e,1],T['Size',e,2]); report(f'錯視量(デルブーフ-円) {d}度',T['DelS',e,1]-T['Size',e,1],T['DelS',e,2]-T['Size',e,2])
    q=lambda k,s:np.hstack([T[k,e,s] for e in(1,2,4)])
    report('円だけ 12か所(偏心度も場所に含む)',q('Size',1),q('Size',2)); report('錯視量 12か所(同上)',q('DelS',1)-q('Size',1),q('DelS',2)-q('Size',2))
A=os.path.join(O,'Attentional_Cueing/Results')
ia=sorted({os.path.basename(f).split('_')[0] for f in glob.glob(A+'/*.mat')},key=lambda s:int(s[1:]))
for nm,ff in(('最尤',fit),('著者の方法',author)):
    a,b=(np.array([ff(*load([f'{A}/{i}_Attn_{s}.mat'])) for i in ia]) for s in(1,2)); report(f'Finlayson 2017 注意の実験, 円だけ, {nm}',a,b)
E=os.path.join(O,'Comparing_Tasks_Ebb')
def pf(f):
    R=sio.loadmat(f,squeeze_me=True,struct_as_record=False)['Results']; el=np.array([x.Element for x in R]);x=np.array([x.Size for x in R],float); y=np.array([1. if np.ndim(z.Response)==0 and z.Response==1 else 0. for z in R]); out=[]
    from scipy.stats import norm
    for e in(1,2,3,4):
        k=el==e; g=lambda p:-np.sum(y[k]*np.log(np.clip(.01+.98*norm.cdf((x[k]-p[0])/np.exp(p[1])),1e-9,1))+(1-y[k])*np.log(np.clip(.99-.98*norm.cdf((x[k]-p[0])/np.exp(p[1])),1e-9,1)))
        out.append(minimize(g,[0,-1.5],method='Nelder-Mead').x[0])
    return out
i5=['S%d'%i for i in range(1,6)]
m1,m2=(np.array([fit(*load([f'{E}/PercMap/Results/{i}_Size_{s}.mat'])) for i in i5]) for s in(1,2)); m=(m1+m2)/2; p=np.array([pf(f'{E}/PsyFuns/Results/{i}_PsyFun_1.mat') for i in i5])
report('エビングハウス(誘導あり), MAPS 1回目x2回目',m1,m2); report('エビングハウス(誘導あり), MAPSxMCS',m,p)

print('== 回復の確認: 真の偏り(人の標準偏差.05, 人x場所.05 -> R=1)から同じ試行数で模擬し、同じ手順で R を出す')
Es=load([f'{D}/{i}_{k}-2_{s}.mat' for i in ids for k in('Size','DelS') for s in(1,2)])[0]
for nm,ff in(('最尤',fit),('著者の方法',author)):
    fr=[]
    for rep in range(12):
        t=[rng.normal(0,.05,(13,1))+rng.normal(0,.05,(13,4)),np.zeros((13,4))]   # 錯視量と、円だけの偏り(0)
        def sim(mu):
            X=Es[rng.integers(0,len(Es),200)]; u=-(X-mu)**2*12+rng.gumbel(size=(200,4)); return X,u.argmax(1)
        y=[np.array([ff(*sim(t[0][i]))-ff(*sim(t[1][i])) for i in range(13)]) for s in(1,2)]
        v,i=comp(*y); fr.append((v,i))
    fr=np.array(fr); print(f'{nm}: 平均の人の分散 {fr[:,0].mean():.4f} (真 .0025), 人x場所 {fr[:,1].mean():.4f} (真 .0025), 比 {fr[:,1].mean()/fr[:,0].mean():.2f}',flush=True)
print('== 一人ずつ除いたときの R の幅(外れた人の影響)')
def loo(name,a,b):
    n=len(a); r=[]
    for i in range(n):
        k=np.arange(n)!=i; v,x=comp(a[k],b[k]); r.append(x/v if v>0 else np.inf)
    print(f'{name}: R {min(r):.2f}〜{max(r):.2f} (中央 {np.median(r):.2f})',flush=True)
for nm,ff in(('最尤',fit),('著者の方法',author)):
    for e,d in((1,1.96),(2,3.92),(4,7.84)):
        T={(k,s):np.array([ff(*load([f'{D}/{i}_{k}-{e}_{s}.mat'])) for i in ids]) for k in('Size','DelS') for s in(1,2)}
        loo(f'{nm} 錯視量 {d}度',T['DelS',1]-T['Size',1],T['DelS',2]-T['Size',2])
    keep=[i for i in ia if i!='S12']   # S12 は正答率28%で、偶然(25%)とほぼ同じ
    a,b=(np.array([ff(*load([f'{A}/{i}_Attn_{s}.mat'])) for i in keep]) for s in(1,2)); report(f'Finlayson 注意の実験(S12を除く), {nm}',a,b)
