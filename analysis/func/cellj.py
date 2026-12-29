import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('analysis/func/judge.py').read())
k=N.index('speed2');e=np.exp(1j*np.radians(np.arange(6)*60+10));S=lambda a,b:(lambda r:(round(float(r[0]),2),round(float(r[1]),4)))(spearmanr(a,b))
for lab,q,y in (('増40',[f'n{i}' for i in ids],abs(WW[:,0])),('公50',[f'p{i}' for i in range(50)],abs(np.array(wp)))):
    ev=[];wc=[];fe=[];ty=[];dirok=[]
    for x in q:
        d=np.load(f'data/analysis/func/c_{x}.npz');m,s=d['mov'].astype(float),d['disc'].astype(float)
        p=(m.mean(2)*e[:,None]).mean(0);p/=abs(p)+1e-12;z=np.einsum('ktc,t->kc',m,p);ev.append((abs(z.mean(1))/np.sqrt((abs(z)**2).mean(1))).mean());dirok.append(np.cos(np.angle(z.mean(1)*e.conj())).mean())
        g=np.einsum('ktc,t->kc',s,p);t=((g.real*(-dy)+g.imag*dx)/np.maximum(np.hypot(dx,dy),1))[:,mm].mean(1);wc.append(((t[2]-t[3])-(t[0]-t[1]))/4)
        ty.append(p);F=np.load(f'data/analysis/func/{x}.npy')[k].astype(float);f=F[:,0]-1j*F[:,1];fe.append((abs(f.mean(1))/np.sqrt((abs(f)**2).mean(1))).mean())
    wc=np.array(wc);aw=abs(wc);print(lab,'細胞のむらのなさ と |W細胞|',S(ev,aw),'と |W|',S(ev,y),'| 流れのむらのなさ と |W細胞|',S(fe,aw),'| 細胞と流れのむら',S(ev,fe),'| |W細胞| と |W|',S(aw,y),'| 向きの合い',np.median(dirok).round(3),'むら幅',np.quantile(ev,[0,.5,1]).round(2),'W細胞>0',(wc>0).sum(),'/',len(wc))
    print('  好きな向き(度)',dict(zip(['4a','4b','4c','4d','5a','5b','5c','5d'],np.degrees(np.angle(np.mean(ty,0))).round())))
