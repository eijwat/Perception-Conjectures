import numpy as np
from scipy.stats import rankdata,spearmanr
D=np.load('data/analysis/func/stim.npz');N=[str(x) for x in D['names']];U,V=D['U'],D['V'];rng=np.random.default_rng(0)
def meas(F):
    a,b=F[:,:,0],-F[:,:,1];r={}
    for k,n in enumerate(N):
        m=~np.isnan(U[k]);u,v=np.where(m,U[k],0),np.where(m,V[k],0);x,y=np.where(m,a[k],0),np.where(m,b[k],0)
        if (u**2+v**2).sum()==0: r[n+' 誤動']=np.hypot(a[k],b[k]).mean();continue
        d=(x*u+y*v).sum(1);r[n+' 大']=(d/(u**2+v**2).sum(1)).mean();r[n+' 向']=(d/np.sqrt((x**2+y**2).sum(1)*(u**2+v**2).sum(1))).mean()
    g=r['speed4 大']
    for k in list(r):
        if k.endswith('大') and k!='speed4 大' or k.endswith('誤動'): r[k+'/比']=r[k]/g
    return r
ids=list(range(4,24))+list(range(44,64));A=np.stack([np.load(f'data/analysis/same_new/S{i:04d}.npz')['A'] for i in ids]).astype(float);WW=(A[:,:,1]-A[:,:,0])/2
L=[float(np.load(f'data/analysis/same_new/S{i:04d}.npz')['loss']) for i in ids]
dy,dx=np.load('data/analysis/same1/rc.npy').T;q=np.hypot(dx,dy);mm=(q>=.14*q.max())&(q<=.98*q.max());wp=[]
for i in range(50):
    d=np.load(f'data/analysis/same1/n{i:03d}.npz');F=d['flow'].astype(float);nm=list(d['names']);T=((F[:,0]*(-dy/np.maximum(q,1))-F[:,1]*(dx/np.maximum(q,1)))[:,mm]).mean(-1);z={c:(T[nm.index(f'ring{c}o')]-T[nm.index(f'ring{c}m')])/2 for c in (48,207)};wp.append((z[207]-z[48])/2)
def tab(q,l):
    R=[meas(np.load(f'data/analysis/func/{x}.npy').astype(float)) for x in q];k=list(R[0]);return k+['検証の誤差'],np.column_stack([[r[j] for r in R] for j in k]+[l])
rk=lambda M:(lambda z:(z-z.mean(0))/z.std(0))(np.apply_along_axis(rankdata,0,M))
def part(X,y,c):
    X,y,c=rk(X),rk(y[:,None])[:,0],rk(c[:,None])[:,0];a=X.T@y/len(y);b=X.T@c/len(y);d=y@c/len(y);return (a-b*d)/np.sqrt(np.maximum((1-b**2)*(1-d**2),1e-9))
res={}
for lab,(k,M),W in (('増40',tab([f'n{i}' for i in ids],L),WW[:,0]),('公50',tab([f'p{i}' for i in range(50)],list(range(50))),np.array(wp))):
    X=rk(M);y=rk(abs(W)[:,None])[:,0];n=len(y);r=X.T@y/n;P=np.stack([rng.permutation(y) for _ in range(10000)]);mx=abs(P@X/n).max(1)
    res[lab]=(r,part(M,abs(W),M[:,k.index('speed4 大')]),rk(M).T@rk(W[:,None])[:,0]/n);print(lab,'測った数',len(k),'一番強い',k[abs(r).argmax()],r[abs(r).argmax()].round(2),'偶然の最大の95%',np.quantile(mx,.95).round(2),'全体のp',(mx>=abs(r).max()).mean())
    if lab=='増40': s=rk(abs(WW[:,1:]).mean(1)[:,None])[:,0];res['で']=X.T@s/n
a,b=res['増40'],res['公50'];sc=np.where(a[0]*b[0]>0,np.minimum(abs(a[0]),abs(b[0])),0)
print('二組の相関の並びの一致',spearmanr(a[0],b[0]));print('機能 | |W| 増40 公50 | 大きさをそろえて 増40 公50 | 向きつきW 増40 公50 | でたらめ(増40)')
for j in np.argsort(-sc): print(k[j],'|',*[x[j].round(2) for x in (a[0],b[0])],'|',*[x[j].round(2) for x in (a[1],b[1])],'|',*[x[j].round(2) for x in (a[2],b[2])],'|',res['で'][j].round(2))
