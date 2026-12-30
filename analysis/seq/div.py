import warnings;warnings.filterwarnings('ignore')
import sys,os,logging,torch,numpy as np;logging.disable(logging.WARNING)
import flyvis
from flyvis.network import NetworkView
from flyvis.utils.chkpt_utils import recover_network
rc=np.load('s2_stim.npz')['rc'];S=np.array([0,.25,.75,1.],'f4')[np.load('seq.npz')['R'][np.load('fing_idx.npy')]];k=np.round(rc[:,1]/13).astype(int);X0=torch.tensor(S[:,k%6]).cuda()
nv=NetworkView('flow/0000/000');net=nv.init_network();net.eval();net.cuda();d=lambda x:np.array([t.decode() if isinstance(t,bytes) else str(t) for t in x[:]]);nd=net.connectome.nodes;ty=d(nd.type);T=list(dict.fromkeys(ty));u,v=nd.u[:],nd.v[:];r1=ty=='R1';pos={(a,b):i for i,(a,b) in enumerate(zip(u[r1],v[r1]))}
J=[];
for t in T:                                   # 型ごと、位相(列の番号を6で割った余り)ごとに、中央の細胞の平均
    i=np.where(ty==t)[0];p=np.array([pos.get((a,b),-1) for a,b in zip(u[i],v[i])]);ok=p>=0;i,p=i[ok],p[ok];c=(abs(k[p])<=9)&(abs(rc[p,0])<=80);J.append([torch.tensor(i[c&(k[p]%6==f)]).cuda() for f in range(6)])
R=[]
with torch.no_grad():
    for q in sys.argv[1:]:
        n=int(q[1:])
        if q[0]=='p': nv=NetworkView(f'flow/0000/{n:03d}');net=nv.init_network(network=net).cuda()
        else: c=torch.load(f'new/{n:04d}/chkpts/chkpt_00021',map_location='cuda',weights_only=False);recover_network(net,c)
        y=torch.cat([net.simulate(x[:,None,None].expand(-1,2,-1,-1),.02,initial_state=net.fade_in_state(2.0,.02,x[:,None]))[:,-1] for x in X0.split(30)]);R.append(torch.stack([torch.stack([y[:,j].mean(1) if len(j) else torch.zeros(len(y)).cuda() for j in a],1) for a in J]).cpu().numpy())
np.savez('out/div.npz',R=np.array(R).astype('f4'),T=T,N=sys.argv[1:]);print(np.array(R).shape)
