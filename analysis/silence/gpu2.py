"""細胞の型を1つずつ止める(その型から出るつながりを全部0)。引数: 出す所 網...。網ごとに (型+1, 図, 6, 2, 721) を半分の細かさで保存。0番目は何も止めない。"""
import warnings;warnings.filterwarnings('ignore')
import sys,os,time,logging,torch,numpy as np;logging.disable(logging.WARNING)
import flyvis
from flyvis.network import NetworkView
from flyvis.utils.chkpt_utils import recover_network,recover_decoder
X=torch.tensor(np.load('sil_stim2.npz')['X']).cuda()[:,:,None];os.makedirs(sys.argv[1],exist_ok=True)
nv=NetworkView('flow/0000/000');net=nv.init_network();dec=nv.init_decoder()['flow'];net.eval();dec.eval();net.cuda();dec.cuda()
d=lambda x:np.array([t.decode() if isinstance(t,bytes) else str(t) for t in x[:]])
P=dict(net.named_parameters());kn=[k for k in P if 'syn_strength' in k];assert len(kn)==1,list(P)
ky=net.edge_params.syn_strength.keys if hasattr(net,'edge_params') else None
if ky is None: raise SystemExit(str([a for a in dir(net) if 'edge' in a]))
src=np.array([str(k[0]) for k in ky]);T=list(dict.fromkeys(d(net.connectome.nodes.type)));assert set(src)<=set(T);print(len(T),len(src),flush=True)
if 'dry' in sys.argv: sys.exit()
with torch.no_grad():
    for q in sys.argv[2:]:
        o=f'{sys.argv[1]}/{q}.npy';t=time.time();i=int(q[1:])
        if os.path.exists(o): continue
        if q[0]=='p': nv=NetworkView(f'flow/0000/{i:03d}');net=nv.init_network(network=net).cuda();dec=nv.init_decoder()['flow'].eval().cuda()
        else: c=torch.load(f'new/{i:04d}/chkpts/chkpt_00021',map_location='cuda',weights_only=False);recover_network(net,c);recover_decoder({'flow':dec},c)
        p=dict(net.named_parameters())[kn[0]];w=p.detach().clone();R=[]
        for ty in [None,['Tm20'],['Tm5c'],['Tm5b'],['Tm5a'],['Tm20','Tm5c','Tm5b','Tm5a'],['Tm16'],['TmY14'],['Tm28']]:
            p.copy_(w)
            if ty: p[torch.tensor(np.where(np.isin(src,ty))[0]).cuda()]=0.
            r=[]
            for b in range(0,len(X),57):
                x=X[b:b+57];f=dec(net.simulate(x,.02,initial_state=net.fade_in_state(1.0,.02,x[:,0])));n,L=f.shape[:2];r.append(torch.stack([f[:,10:40].reshape(n,6,5,2,721).mean(2)[:,k] for k in range(6)],1).half().cpu().numpy())
            R.append(np.concatenate(r))
        p.copy_(w);np.save(o,np.stack(R));print(q,round(time.time()-t,1),flush=True)
open(sys.argv[1]+'/types.txt','w').write('\n'.join(T))
