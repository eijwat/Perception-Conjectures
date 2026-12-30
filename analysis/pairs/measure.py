"""図ごとの錯視の量。M(網の名前の列) -> 名前, 値(網×錯視), 半分ずつの値(2×網×錯視), 補助の量。どれも正 = 人で言われる向き(蛇だけは大きさ)。"""
import numpy as np,csv,warnings;warnings.filterwarnings('ignore')
Z=np.load('data/analysis/pairs/stim.npz');LAB=[str(x).split('|') for x in Z['label']]
c=np.load('data/analysis/func/flip_000.npz')['rc'];cy,cx=c[:,0],c[:,1];r=np.hypot(cx,cy);dg=np.degrees
T=list(csv.reader(open('conjectures/PC-004/data/networks.csv',encoding='utf-8-sig')));TH=T[0];TR={x[1]:np.array([float(v) for v in x[2:]]) for x in T[1:]};col=lambda q,n:TR[q][TH.index(n)-2]
DF=np.load('conjectures/PC-004/data/disk_flow.npz');DN=list(DF['net']);DFL=DF['flow']
def one(q,d='s',F=None):
    X_=F is not None
    if not X_: F=np.load(f'data/analysis/pairs/{d}/{q}.npy').astype(float)
    vx,vy=F[:,:,0],-F[:,:,1];I={};H={};A={}
    ix=lambda *k:[i for i,l in enumerate(LAB) if all(a is None or a==b for a,b in zip(k,l))]
    def put(n,v): v=np.asarray(v,float);I[n]=np.mean(v);H[n]=(np.mean(v[::2]),np.mean(v[1::2]))
    W=slice(2,8);R=(r>40)&(r<165);tg=((-cy*vx+cx*vy)/np.maximum(r,1))[:,W][:,:,R].mean((1,2));rd=((cx*vx+cy*vy)/np.maximum(r,1))[:,W][:,:,R].mean((1,2))
    s=lambda k:np.array([int(LAB[i][2]) for i in k]);p,m,z=ix('pinna','35'),ix('pinna','-35'),ix('pinna','0');t=(tg[p]*s(p)-tg[m]*s(m))/2;e=(rd[p]*s(p)+rd[m]*s(m))/2
    put('ピンナ',-dg(np.arctan2(t,e)));A['ピンナ 生']=-t.mean();A['拡大の答え']=(rd[z]*s(z)).mean()
    v=[]
    for a in (45,135,225,315):
        an={}
        for n,wx,wy in (('横',312,78),('縦',78,312),('正',156,156)):
            q_=(abs(cx)<wx/2)&(abs(cy)<wy/2);i=ix('barber',n,str(a))[0];an[n]=dg(np.arctan2(vy[i,W][:,q_].mean()*np.sign(np.sin(np.radians(a))),vx[i,W][:,q_].mean()*np.sign(np.cos(np.radians(a)))))
        v.append((an['縦']-an['横'])/2)
    put('看柱',v)
    def ft(i,s_):
        o=[]
        for b in (range(2,8) if X_ else range(1,9)): x0=s_*(4*(5*b+2)-100);o.append(s_*vx[i,b][(abs(cy)<45)&(abs(cx-x0)<65)].mean())
        return np.array(o)
    v=[]
    for lv in ('0.15','0.85'):
        for s_ in (1,-1):
            a,b=ix('foot','縞'+lv,str(s_));u=ix('foot','灰'+lv,str(s_))[0];d_=(ft(a,s_)-ft(b,s_))/2;v.append(np.sqrt((d_**2).mean())/abs(ft(u,s_).mean()))
    put('足踏み',v)
    pj=lambda i,a,q_,w:(vx[i,w][:,q_]*np.cos(np.radians(a))+vy[i,w][:,q_]*np.sin(np.radians(a))).mean();C=r<38;S=(r>70)&(r<165);v=[];g=[]
    for i in ix('induce','動'):
        a=int(LAB[i][2]);j=ix('induce','止',str(a))[0];v.append(-(pj(i,a,C,W)-pj(j,a,C,W))/pj(i,a,S,W))
    put('誘導',v);al=r<170
    if not X_: put('残効',[-pj(i,int(LAB[i][2]),al,slice(7,10))/pj(i,int(LAB[i][2]),al,slice(2,6)) for i in ix('mae')])
    put('基本波ぬき',[-pj(i,int(LAB[i][2]),al,W)/pj(ix('mf','あり',LAB[i][2])[0],int(LAB[i][2]),al,W) for i in ix('mf','ぬき')])
    v=[]
    for i in ix('plaid'):
        if LAB[i][1]=='I': continue
        a=np.radians(int(LAB[i][2]));x,y=vx[i,W][:,al].mean(),vy[i,W][:,al].mean();v.append(int(LAB[i][1][2:])*dg(np.arctan2(-x*np.sin(a)+y*np.cos(a),x*np.cos(a)+y*np.sin(a))))
    put('重ね縞',[np.mean(v[i::4]) for i in range(4)] if 0 else v)
    v=[]
    for n,sg in (('横中',1),('縦中',-1)):
        for a in (45,135,225,315):
            i=ix('ouchi',n,str(a))[0];g_=lambda q_:dg(np.arctan2(vy[i,W][:,q_].mean()*np.sign(np.sin(np.radians(a))),vx[i,W][:,q_].mean()*np.sign(np.cos(np.radians(a)))));v.append(sg*(g_(r<55)-g_((r>95)&(r<165)))/2)
    put('オオウチ',v)
    if X_: return I,H,A
    G=col(q,'speed4 大');I['薄いと遅い']=1-col(q,'con0.2 大')/G;I['暗いと遅い']=1-col(q,'lum0.3 大')/G;I['逆ファイ']=-col(q,'revphi 大')/G
    f=DFL[DN.index(q)].astype(float).reshape(3,3,2,-1);M0=(r>=.35*r.max())&(r<=.98*r.max());tt=((-cy*f[:,:,0]-cx*f[:,:,1])/np.maximum(r,1))[:,:,M0].mean(2);sn=-(tt[:,0]-tt[:,1])/2;I['蛇']=sn.mean();H['蛇']=(sn[:1].mean(),sn[1:].mean())
    return I,H,A
def M(qs,d='s'):
    O=[one(q,d) for q in qs];n=list(O[0][0]);V=np.array([[o[0][k] for k in n] for o in O]);h=np.array([[[o[1].get(k,(np.nan,)*2)[j] for k in n] for o in O] for j in (0,1)]);return n,V,h,[o[2] for o in O]
