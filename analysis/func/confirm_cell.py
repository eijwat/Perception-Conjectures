import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('analysis/func/judge.py').read())
ni=list(range(24,40))+list(range(64,88));NQ=[f'n{i}' for i in ni];NW=np.array([(lambda a:(a[0,1]-a[0,0])/2)(np.load(f'data/analysis/same_new/S{i:04d}.npz')['A'].astype(float)) for i in ni])
k=N.index('speed2');e=np.exp(1j*np.radians(np.arange(6)*60+10));S=lambda a,b:(lambda r:(round(float(r[0]),2),round(float(r[1]),4)))(spearmanr(a,b))
def fit(m,js):
    X=np.concatenate([m[j].T for j in js]);Y=np.concatenate([np.full(721,e[j]) for j in js]);G=X.T@X;return np.linalg.solve(G+1e-4*np.trace(G)/8*np.eye(8),X.T@Y)
for lab,q,y in (('新40',NQ,abs(NW)),('公50',[f'p{i}' for i in range(50)],abs(np.array(wp)))):
    ev=[];wc=[];fe=[];ok=[]
    for x in q:
        d=np.load(f'data/analysis/func/d_{x}.npz');m,s=d['mov'].astype(float),d['disc'].astype(float);B=fit(d['mov4'].astype(float),range(6))
        z=np.stack([m[j].T@B for j in range(6)]);ev.append((abs(z.mean(1))/np.sqrt((abs(z)**2).mean(1))).mean());ok.append(np.cos(np.angle(z.mean(1)*e.conj())).mean())
        g=np.stack([a.T@B for a in s]);t=((g.real*(-dy)+g.imag*dx)/np.maximum(np.hypot(dx,dy),1))[:,mm].mean(1);wc.append(((t[2]-t[3])-(t[0]-t[1]))/4)
        F=np.load(f'data/analysis/func/{x}.npy')[k].astype(float);f=F[:,0]-1j*F[:,1];fe.append((abs(f.mean(1))/np.sqrt((abs(f)**2).mean(1))).mean())
    wc=np.array(wc);aw=abs(wc);print(lab,'向きの合い',np.quantile(ok,[.1,.5]).round(3),'むら幅',np.quantile(ev,[0,.5,1]).round(2),'| 細胞のむらのなさ と |W細胞|',S(ev,aw),'と |W|',S(ev,y),'| 流れのむらのなさ と |W細胞|',S(fe,aw),'| 細胞と流れのむら',S(ev,fe),'| |W細胞| と |W|',S(aw,y),'向きつき',S(wc,[a for a in (WW[:,0] if lab=='x' else (NW if lab=='新40' else wp))]),'W細胞>0',(wc>0).sum(),'/',len(wc))
