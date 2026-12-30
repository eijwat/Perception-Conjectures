"""55番。引数: 出す所 網...。止まった並びの落ち着いた答え。[幅,並び,8型]"""
import warnings;warnings.filterwarnings('ignore')
import sys,os,time,logging,torch,numpy as np;logging.disable(logging.WARNING)
import flyvis
from flyvis.network import NetworkView
from flyvis.utils.chkpt_utils import recover_network
Z=np.load('s2_stim.npz');rc=Z['rc'];out=sys.argv[1];os.makedirs(out,exist_ok=True);S=np.array([0,.25,.75,1.],'f4')[np.load('seq.npz')['R']]
nv=NetworkView('flow/0000/000');net=nv.init_network();net.eval();net.cuda()
d=lambda x:np.array([t.decode() if isinstance(t,bytes) else str(t) for t in x[:]]);nd=net.connectome.nodes;ty=d(nd.type);O=[f'T{a}{b}' for a in (4,5) for b in 'abcd'];I=torch.tensor(np.stack([np.where(ty==o)[0] for o in O])).cuda()
pos={(a,b):i for i,(a,b) in enumerate(zip(nd.u[:][ty=='R1'],nd.v[:][ty=='R1']))};cc=rc[[pos[(a,b)] for a,b in zip(nd.u[:][ty=='T4a'],nd.v[:][ty=='T4a'])]];kx=np.round(cc[:,1]/13).astype(int);W=torch.tensor((kx>=-12)&(kx<12)&(abs(cc[:,0])<=80)).cuda();k=np.round(rc[:,1]/13).astype(int)
X=torch.tensor(np.concatenate([S[:,(k//w)%6] for w in (1,2)])).cuda();X4=torch.tensor(Z['X'][15:21]).cuda()[:,:,None]
g=lambda y:torch.stack([y[...,j][...,W].relu().mean(-1) for j in I],-1)
with torch.no_grad():
    for q in sys.argv[2:]:
        o=f'{out}/{q}.npz';t=time.time();i=int(q[1:])
        if os.path.exists(o): continue
        if q[0]=='p': nv=NetworkView(f'flow/0000/{i:03d}');net=nv.init_network(network=net).cuda()
        else: c=torch.load(f'new/{i:04d}/chkpts/chkpt_00021',map_location='cuda',weights_only=False);recover_network(net,c)
        A=[]
        for b in range(0,len(X),100): x=X[b:b+100][:,None,None];y=net.simulate(x.expand(-1,2,-1,-1),.02,initial_state=net.fade_in_state(2.0,.02,x[:,0]));A.append(g(y[:,-1]).cpu().numpy())
        y=net.simulate(X4,.02,initial_state=net.fade_in_state(1.0,.02,X4[:,0]))[:,12:];np.savez(o,A=np.concatenate(A).reshape(2,-1,8),P=g(y).mean(1).cpu().numpy());print(q,round(time.time()-t,1),flush=True)
