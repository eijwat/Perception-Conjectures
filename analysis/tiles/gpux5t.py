"""55番。引数: 出す所 tiles.npz 網...。タイルごとに T4・T5 の8種の答え(中央24列、最後の2周期の平均)。"""
import warnings;warnings.filterwarnings('ignore')
import sys,os,time,logging,torch,numpy as np;logging.disable(logging.WARNING)
import flyvis
from flyvis.network import NetworkView
from flyvis.utils.chkpt_utils import recover_network
Z=np.load('s2_stim.npz');rc=Z['rc'];out=sys.argv[1];os.makedirs(out,exist_ok=True);XX=np.load(sys.argv[2])['X'];K0=int(os.environ.get('SKIP','48'))
nv=NetworkView('flow/0000/000');net=nv.init_network();net.eval();net.cuda()
d=lambda x:np.array([t.decode() if isinstance(t,bytes) else str(t) for t in x[:]]);nd=net.connectome.nodes;ty=d(nd.type);O=[f'T{a}{b}' for a in (4,5) for b in 'abcd'];I=torch.tensor(np.stack([np.where(ty==o)[0] for o in O])).cuda()
pos={(a,b):i for i,(a,b) in enumerate(zip(nd.u[:][ty=='R1'],nd.v[:][ty=='R1']))};cc=rc[[pos[(a,b)] for a,b in zip(nd.u[:][ty=='T4a'],nd.v[:][ty=='T4a'])]];kx=np.round(cc[:,1]/13).astype(int);W=torch.tensor((kx>=-12)&(kx<12)&(abs(cc[:,0])<=80)).cuda()
X4=torch.tensor(Z['X'][15:21]).cuda()[:,:,None]
def act(x,k): y=net.simulate(x,.005,initial_state=net.fade_in_state(1.0,.005,x[:,0]));return torch.stack([y[:,k:][:,:,j][:,:,W].relu().mean((1,2)) for j in I],1).cpu().numpy()
with torch.no_grad():
    for q in sys.argv[3:]:
        o=f'{out}/{q}.npz';t=time.time();i=int(q[1:])
        if os.path.exists(o): continue
        if q[0]=='p': nv=NetworkView(f'flow/0000/{i:03d}');net=nv.init_network(network=net).cuda()
        else: c=torch.load(f'new/{i:04d}/chkpts/chkpt_00021',map_location='cuda',weights_only=False);recover_network(net,c)
        tc=[p for n_,p in net.named_parameters() if 'time_const' in n_][0];print('τ<20ms の型',int((tc<.02).sum()),'/',tc.numel(),end=' ')
        if os.environ.get('TAU'): tc.clamp_(min=.02)
        A=[]
        for b in range(0,len(XX),12): A.append(act(torch.tensor(XX[b:b+12].astype('f4')).cuda()[:,:,None],K0))
        np.savez(o,A=np.concatenate(A),P=act(X4.repeat_interleave(4,1),48));print(q,round(time.time()-t,1),flush=True)
