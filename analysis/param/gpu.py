import warnings;warnings.filterwarnings('ignore')
import sys,os,logging,torch,numpy as np;logging.disable(logging.WARNING)
import flyvis
from flyvis.network import NetworkView
from flyvis.utils.chkpt_utils import recover_network
X=torch.tensor(np.load('s2_stim.npz')['X'][:9]).cuda()[:,:,None];X=torch.cat([X,torch.full_like(X[:1],.5)]);nv=NetworkView('flow/0000/000');net=nv.init_network();net.eval();net.cuda()
d=lambda x:np.array([t.decode() if isinstance(t,bytes) else str(t) for t in x[:]]);ty=d(net.connectome.nodes.type);T=list(dict.fromkeys(ty));ix=torch.tensor(np.array([T.index(t) for t in ty])).cuda();cnt=torch.bincount(ix).float();K=net.edge_params.syn_strength.keys;pn=[k for k,_ in net.named_parameters()];print(pn);R={}
mean=lambda a:torch.zeros(len(T)).cuda().index_add_(0,ix,a)/cnt
with torch.no_grad():
    for q in sys.argv[1:]:
        i=int(q[1:])
        if q[0]=='p': nv=NetworkView(f'flow/0000/{i:03d}');net=nv.init_network(network=net).cuda()
        else: c=torch.load(f'new/{i:04d}/chkpts/chkpt_00021',map_location='cuda',weights_only=False);recover_network(net,c)
        y=net.simulate(X,.005,initial_state=net.fade_in_state(1.0,.005,X[:,0]))[:,-1];g=mean(y[9]);z=y[:9];v=torch.stack([mean((a-mean(a)[ix])**2) for a in z]).mean(0).sqrt();P=dict(net.named_parameters());R.setdefault('N',[]).append(q);R.setdefault('gray',[]).append(g.cpu().numpy());R.setdefault('sd',[]).append(v.cpu().numpy())
        for n in pn: R.setdefault(n,[]).append(P[n].cpu().numpy().ravel().copy())
np.savez('out/param.npz',T=T,E=['>'.join(map(str,k[:2])) for k in K],**{k:np.array(v) for k,v in R.items()})
