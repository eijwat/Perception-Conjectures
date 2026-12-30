import sys;sys.path.insert(0,'analysis/pairs')
import stim as s0;from stim import *
J=[];add=lambda n,f:J.append((n,f))
def barber(a,wx,wy,p,v,q):
    a=np.radians(a);W=(abs(X)<wx/2)&(abs(Y)<wy/2);return lambda f:sm(np.where(W,.5+.5*q*np.sin(2*np.pi*(X*np.cos(a)+Y*np.sin(a)-v*f)/p),.5))
for n,p,v,q in (('周40',40,4,1),('周78',78,4,1),('速2',52,2,1),('速8',52,8,1),('薄',52,4,.4)):
    for a in (45,135,225,315):
        for w,wx,wy in (('横',312,78),('縦',78,312)): add(f'barber{n}|{w}|{a}',barber(a,wx,wy,p,v,q))
def plaid(a,s,d1,d2,p,V,q):
    t=[np.radians(a+s*d) for d in (d1,d2)];v=[V*np.cos(np.radians(d)) for d in (d1,d2)];return lambda f:sm(.5+.25*q*sum(np.sin(2*np.pi*(X*np.cos(b)+Y*np.sin(b)-u*f)/p) for b,u in zip(t,v)))
for n,d1,d2,p,V,q in (('周78',20,55,78,4,1),('角10-45',10,45,52,4,1),('角30-65',30,65,52,4,1),('速2',20,55,52,2,1),('薄',20,55,52,4,.4)):
    for a in (0,90,180,270):
        for s in (1,-1): add(f'plaid{n}|{s}|{a}',plaid(a,s,d1,d2,p,V,q))
for n,rad,v,gr in (('半30',30,4,0),('半70',70,4,0),('速2',50,2,0),('速8',50,8,0),('灰',50,4,1)):
    for k in range(6):
        a=np.radians(60*k+10);add(f'induce{n}|動|{60*k+10}',(lambda k,a,v,rad,gr:lambda f:np.where(P<rad,.5 if gr else TY[k][:N,:N],tr(TX[k],a,v*f)))(k,a,v,rad,gr))
for n,rad in (('半30',30),('半70',70),('半50',50),('灰',50)):
    for k in range(6): add(f'induce{n}|止|{60*k+10}',(lambda k,a,rad,gr:lambda f:np.where(P<rad,.5 if gr else TY[k][:N,:N],tr(TX[k],a,0)))(k,np.radians(60*k+10),rad,n=='灰'))
def lines(a,s,L):
    t=np.radians(a+90+s*45);D=np.radians(a)       # 線の向き。法線は動きから45度
    rg=np.random.default_rng(5);C=rg.uniform(-230,230,(400,2));K=[]
    for q in C:
        if all(np.hypot(*(q-k))>62 for k in K): K.append(q)
    def F(f):
        im=np.full((N,N),.5)
        for i,(x,y) in enumerate(K):
            x,y=(x+3*f*np.cos(D)+230)%460-230,(y+3*f*np.sin(D)+230)%460-230;u=(X-x)*np.cos(t)+(Y-y)*np.sin(t);v=-(X-x)*np.sin(t)+(Y-y)*np.cos(t);im[(abs(u)<L/2)&(abs(v)<7)]=i%2
        return sm(im)
    return F
for L in (40,60):
    for a in (0,90,180,270):
        for s in (1,-1): add(f'line{L}|{s}|{a}',lines(a,s,L))
if __name__=='__main__':
    torch.set_num_threads(1);go=lambda j:EYE(torch.tensor(np.stack([j[1](f) for f in range(T)]),dtype=torch.float32)[:,None]).reshape(T,-1).numpy()
    with ThreadPoolExecutor(6) as ex: R=np.stack(list(ex.map(go,J))).astype('f4')
    np.savez('data/analysis/pairs/stim2.npz',X=R,label=[j[0] for j in J]);print(R.shape)
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    nm=[j[0] for j in J];w=['line40|1|0','line60|1|0','line60|-1|0','plaid角30-65|1|0','plaid周78|1|0','induce灰|動|10'];fig,ax=plt.subplots(2,6,figsize=(15,5))
    for q,k in enumerate(w):
        for r_,f in enumerate((10,20)): ax[r_,q].imshow(J[nm.index(k)][1](f),cmap='gray',vmin=0,vmax=1);ax[r_,q].axis('off');ax[r_,q].plot([191],[191],'r+')
    plt.tight_layout();plt.savefig('data/analysis/pairs/look2.png',dpi=60)
