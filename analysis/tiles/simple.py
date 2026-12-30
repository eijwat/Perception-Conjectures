"""かんたんな模型(二点の HRC、明暗に分けた HRC、三腕の伝導模型)に、同じ反転図を1列ずつの縞として見せる。定数は記憶にある文献値に近い物で、時定数を変えて見る。"""
import numpy as np
from math import e
def stim(H,c,sd,F=240,dt=5):               # 5msきざみ。mkflip と同じ作り
    hold=H*20//dt;n=F//hold+1;g=np.random.default_rng(1000*H+sd);s0=np.repeat([1,-1],24)[g.permutation(48)];fl=np.ones((n,48))
    if c=='毎回': fl=((-1.)**np.arange(n))[:,None]*fl
    if c=='全体': fl=g.permutation(np.resize([1,-1],n))[:,None]*fl
    if c=='列別': fl=g.choice([1,-1],(n,48))
    return np.stack([fl[t]*s0[(np.arange(48)-t)%48] for t in range(n)])[np.arange(F)//hold]
def filt(s,k): return np.stack([np.convolve(s[:,i],k)[:len(s)] for i in range(s.shape[1])],1)
def model(s,name,tau):
    t=np.arange(0,1000,5.);lp=t/tau**2*np.exp(-t/tau)*5;hp=np.gradient(lp)*tau/5*2;a,b=filt(s,lp),filt(s,hp);L,R=(lambda x:np.roll(x,1,1)),(lambda x:np.roll(x,-1,1));re=lambda x:np.maximum(x,0)
    if name=='HRC': o=L(a)*b-R(a)*b
    if name=='明暗HRC': o=re(L(a))*re(b)-re(R(a))*re(b)+re(-L(a))*re(-b)-re(-R(a))*re(-b)
    if name=='三腕':
        def arm(s_,p,q):                   # p=先に来る側, q=後の側
            g1,g2,g3=.3*re(-s_*p),.1*re(s_*b),.3*re(s_*q);V=(60*g2-30*(g1+g3))/(1+g1+g2+g3);return re(V)**2
        g=8;a*=g;b=b*g;o=sum(arm(z,L(a),R(a))-arm(z,R(a),L(a)) for z in (1,-1))
    return o[80:].mean()
for name in ('HRC','明暗HRC','三腕'):
    for tau in (20,50,150):
        G={(H,c):np.array([model(stim(H,c,k),name,tau) for k in range(8)]) for H in (1,2,3,4,6,10) for c in ('なし','毎回','全体','列別')};b=max(abs(v.mean()) for (H,c),v in G.items() if c=='なし')
        print(name,f'τ{tau}ms',' | '.join(f'{H*20}ms '+' '.join(f'{G[H,c].mean()/b:+.2f}' for c in ('なし','毎回','全体','列別')) for H in (1,2,3,4,6,10)))
