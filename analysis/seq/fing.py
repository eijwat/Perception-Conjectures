"""55番。引数: 出す所 網...。[条件(止・右1/4・左1/4・右1/16・左1/16), 並び240, 8型]"""
import warnings;warnings.filterwarnings('ignore')
import sys,os,time,logging,torch,numpy as np;logging.disable(logging.WARNING)
import flyvis
from flyvis.network import NetworkView
from flyvis.utils.chkpt_utils import recover_network
Z=np.load('s2_stim.npz');rc=Z['rc'];out=sys.argv[1];os.makedirs(out,exist_ok=True);z=np.load('seq.npz');S=np.array([0,.25,.75,1.],'f4')[z['R'][np.load('fing_idx.npy')]]
nv=NetworkView('flow/0000/000');net=nv.init_network();net.eval();net.cuda()
d=lambda x:np.array([t.decode() if isinstance(t,bytes) else str(t) for t in x[:]]);nd=net.connectome.nodes;ty=d(nd.type);O=[f'T{a}{b}' for a in (4,5) for b in 'abcd'];I=torch.tensor(np.stack([np.where(ty==o)[0] for o in O])).cuda()
pos={(a,b):i for i,(a,b) in enumerate(zip(nd.u[:][ty=='R1'],nd.v[:][ty=='R1']))};cc=rc[[pos[(a,b)] for a,b in zip(nd.u[:][ty=='T4a'],nd.v[:][ty=='T4a'])]];kx=np.round(cc[:,1]/13).astype(int);W=torch.tensor((kx>=-12)&(kx<12)&(abs(cc[:,0])<=80)).cuda();k=rc[:,1]/13
F=140;t=np.arange(F)*.25*4/13           # 5ms、4画素/20ms → 列。1周期 97.5こま
def film(v):
    p=np.round(k)[None]-v*t[:,None];a=np.floor(p).astype(int);f=(p-a).astype('f4');return S[:,a%6]*(1-f)+S[:,(a+1)%6]*f
g=lambda y:torch.stack([y[...,j][...,W].relu().mean(-1) for j in I],-1)
X4=torch.tensor(Z['X'][15:21]).cuda()[:,:,None].repeat_interleave(4,1);MV=[torch.tensor(film(v)) for v in (1,-1)];X0=torch.tensor(S[:,np.round(k).astype(int)%6]).cuda()
with torch.no_grad():
    for q in sys.argv[2:]:
        o=f'{out}/{q}.npz';t0=time.time();i=int(q[1:])
        if os.path.exists(o): continue
        if q[0]=='p': nv=NetworkView(f'flow/0000/{i:03d}');net=nv.init_network(network=net).cuda()
        else: c=torch.load(f'new/{i:04d}/chkpts/chkpt_00021',map_location='cuda',weights_only=False);recover_network(net,c)
        A=[torch.cat([g(net.simulate(x[:,None,None].expand(-1,2,-1,-1),.02,initial_state=net.fade_in_state(2.0,.02,x[:,None]))[:,-1]) for x in X0.split(30)])]
        for am in (.25,.0625):
            for m in MV: A.append(torch.cat([g(net.simulate(x,.005,initial_state=net.fade_in_state(1.0,.005,x[:,0]))[:,42:]).mean(1) for x in ((.5+am*(b.cuda()-.5))[:,:,None] for b in m.split(12))]))
        y=net.simulate(X4,.005,initial_state=net.fade_in_state(1.0,.005,X4[:,0]))[:,48:];np.savez(o,A=torch.stack(A).cpu().numpy(),P=g(y).mean(1).cpu().numpy());print(q,round(time.time()-t0,1),flush=True)
