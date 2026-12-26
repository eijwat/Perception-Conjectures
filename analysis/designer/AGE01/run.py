import sys,time,json,os;sys.path.insert(0,'analysis/designer/AGE01')
from lib import *
torch.set_num_threads(2); part=int(sys.argv[1])
L=dict(lum=[.7,.5,.35,.2],con=[.7,.5,.35,.2],blur=[.3,.5,.7,1.],tau=[1.3,1.6,2.,3.],inh=[.98,.95,.9,.8],exc=[.98,.95,.9,.8],all=[.98,.95,.9,.8])
for i in range(part,20,4):
    p=f'data/analysis/age01/n{i:03d}.json'
    if os.path.exists(p): continue
    t=time.time(); net,dec=load(i); f,a=sim(net,dec,X,keepact=True); R=[dict(net=i,kind='base',v=1.,seed=0,**measure(f))]
    tp=net.connectome.nodes.type[:]; _,inv=np.unique(tp,return_inverse=True); s=a[-6:].std((0,1)).numpy()**2; sd=torch.tensor(np.sqrt(np.bincount(inv,s)/np.bincount(inv))[inv],dtype=torch.float32); del a
    for k,vs in L.items():
        for v in vs: h=edit(net,k,v); R.append(dict(net=i,kind=k,v=v,seed=0,**measure(sim(net,dec,inp(X,k,v))))); restore(net,h)
    for v in(.3,.6,1.,1.5):
        for q in range(3): R.append(dict(net=i,kind='noise',v=v,seed=q,**measure(sim(net,dec,X,sd*v,q))))
    json.dump(R,open(p,'w'),default=float); print(i,round(time.time()-t),flush=True)
