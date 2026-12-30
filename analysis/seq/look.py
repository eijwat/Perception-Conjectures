import numpy as np,glob,os,sys
d=sys.argv[1] if len(sys.argv)>1 else 'out';Z=np.load('data/analysis/seq/seq.npz');R,mir,inv=Z['R'],Z['mir'],Z['inv'];w=4**np.arange(6);can=lambda X:np.min([np.roll(X,k,1)@w for k in range(6)],0);rep=can(R);idx=lambda s:int(np.searchsorted(rep,can(np.array([s]))[0]))
fs=sorted(glob.glob(f'data/analysis/seq/{d}/*.npz'));n=len(fs);ang=np.radians(np.arange(6)*60+10);DD=np.stack([np.cos(ang),np.sin(ang)]);st=lambda i:''.join('黒灰薄白'[v] for v in R[i]);c=np.arange(len(rep))<mir
def sig(p,k=slice(0,8)):
    z=np.load(p);P=DD@z['P'];sp=((P/np.maximum(np.linalg.norm(P,axis=0),1e-9)));v=(z['A'][:,:,k]*sp[0,k]).sum(-1);nf=np.mean((z['P'][:,k]*(DD.T@sp[:,k])).sum(1));return (v-v[:,mir])/2/nf
Q=np.stack([sig(p) for p in fs]);print('網',n)
def table(m,k):
    t=[np.roll(R,-j,1) for j in range(k)];code=sum(t[j]*4**j for j in range(k));F=np.zeros((len(R),4**k));[np.add.at(F,(np.arange(len(R)),code[:,j]),1) for j in range(6)];F=F-F[mir];U=F[c];f=np.random.default_rng(0).integers(0,10,len(U));y=m[c];pr=np.zeros_like(y)
    for a in range(10): A=U[f!=a];pr[f==a]=U[f==a]@np.linalg.solve(A.T@A+.1*np.eye(A.shape[1]),A.T@y[f!=a])
    o=np.zeros(len(R));o[c]=pr;return 1-((y-pr)**2).sum()/(y**2).sum(),o
for g in (0,1):
    q=Q[:,g];m=np.median(q,0);ag=np.maximum((q>0).mean(0),(q<0).mean(0));r2,p2=table(m,2);r3,p3=table(m,3);r4,p4=table(m,4);cc=np.corrcoef(q[:,c]);print(f'== 幅{g+1} 網どうしの似かた {np.median(cc[np.triu_indices(n,1)]):.2f} 当てる割合 2つの表 {r2:.2f} 3つの表 {r3:.2f} 4つの表 {r4:.2f} そろい90%以上 {(ag[c]>=.9).sum()}/{c.sum()}')
    for nm,s in (('蛇(黒灰白薄)に近い 黒灰灰白薄薄',(0,1,1,3,2,2)),('黒黒灰白白薄',(0,0,1,3,3,2)),('坂 黒灰薄白+',(0,0,1,2,3,3))): i=idx(s);print('  基準',nm,f'{m[i]:+.3f} そろい {ag[i]:.2f}')
    for i in sorted(np.where(c&(ag>=.9))[0],key=lambda i:-abs(m[i]))[:14]: j=i if m[i]>0 else mir[i];print('  ',st(j),f'右へ {abs(m[i]):.3f} そろい {ag[i]:.2f} 3つの表 {p3[i]*np.sign(m[i]):+.3f} | 白黒反転 {m[inv[j]]:+.3f}')
