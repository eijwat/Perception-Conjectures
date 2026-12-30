"""できた映像の確かめ: 形、正解の流れが1/4か、コントラストがそろうか、もとの FlyVis の描き方と同じか。"""
import numpy as np,sys;sys.path.insert(0,'analysis/same')
Z=np.load('data/analysis/age02/clips.npz');S=list(Z['scenes']);c=np.load('data/analysis/same1/rc.npy');d=np.hypot(*(c[:,None]-c[None]).transpose(2,0,1));I,J=np.where((d>0)&(d<16)&(np.arange(721)[:,None]<np.arange(721)));print('場面',len(S),'隣の組',len(I))
sd=lambda x:x.std(-1).mean();nb=lambda x:np.sqrt(((x[...,I]-x[...,J])**2).mean(-1)).mean();R=[];bad=0
for s in S:
    for j in range(3):
        a,f,b,g=[Z[f'{k}_{s}_{j}_{v}'] for k,v in (('a','lum'),('a','flow'),('s','lum'),('s','flow'))];n=len(a);assert len(b)==4*n==len(g) and len(f)==n and a.shape[1:]==(1,721) and f.shape[1:]==(2,721) and np.isfinite(b).all() and np.isfinite(g).all()
        b0=b.reshape(n,4,1,721);g0=g.reshape(n,4,2,721);bad+=(b0[:,3]!=a).any();mag=lambda x:np.hypot(x[...,0,:],x[...,1,:]).mean()
        mi=b0[1:,:3];re=(a[:-1]+a[1:])*0;A0=.5*(sd(a[:-1])+sd(a[1:]));N0=.5*(nb(a[:-1])+nb(a[1:]))
        R.append((s,abs(g0[:,0]*4-f).max(),mag(g)/mag(f),g0.sum(1).ravel()@f.ravel()/(f.ravel()@f.ravel()),sd(mi)/A0,nb(mi)/N0,sd(b)/sd(a),nb(b)/nb(a),b.mean()/a.mean(),abs(np.diff(b,axis=0)).mean()/abs(np.diff(a,axis=0)).mean(),mag(f)))
q=np.array([r[1:] for r in R],float);print('4枚目がもとの絵と違う本数',bad)
for k,n in enumerate(['1枚目の流れ×4 と、もとの流れの差の最大','流れの大きさの比(遅い/もと)','4枚の流れの和を、もとの流れに回帰した傾き','作った絵のコントラスト比(全体のSD)','作った絵のコントラスト比(隣どうしの差)','映像全体の SD の比','映像全体の隣どうしの差の比','明るさの比','1コマごとの変化の比']): print(n,'中央',np.median(q[:,k]).round(4),'最小',q[:,k].min().round(4),'最大',q[:,k].max().round(4))
print('場面ごと(隣どうしの差の比、流れの比):',[(s,round(float(np.mean([r[5] for r in R if r[0]==s])),3),round(float(np.mean([r[2] for r in R if r[0]==s])),3)) for s in S])
