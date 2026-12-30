"""55番。引数: 出す所 mode(sum か path) 網...。T4・T5 の答え(中央の列、半径6以内の平均、relu)を図ごとに。"""
import warnings;warnings.filterwarnings('ignore')
import sys,os,time,logging,torch,numpy as np;logging.disable(logging.WARNING)
import flyvis
from flyvis.network import NetworkView
from flyvis.utils.chkpt_utils import recover_network,recover_decoder
X=torch.tensor(np.load('t45_stim.npz')['X']).cuda()[:,:,None];out,mode=sys.argv[1:3];os.makedirs(out,exist_ok=True)
nv=NetworkView('flow/0000/000');net=nv.init_network();dec=nv.init_decoder()['flow'];net.eval();net.cuda();dec.eval();dec.cuda()
d=lambda x:np.array([t.decode() if isinstance(t,bytes) else str(t) for t in x[:]]);nd=net.connectome.nodes;ty=d(nd.type);u,v=nd.u[:],nd.v[:];near=(abs(u)<=6)&(abs(v)<=6)&(abs(u+v)<=6)
O=[f'T{a}{b}' for a in (4,5) for b in 'abcd'];I=[torch.tensor(np.where((ty==o)&near)[0]).cuda() for o in O]
kn=[k for k,_ in net.named_parameters() if 'syn_strength' in k][0];ky=net.edge_params.syn_strength.keys;src=np.array([str(k[0]) for k in ky]);tgt=np.array([str(k[1]) for k in ky])
if mode=='sum': C=[('もと',None),('Tm5b',src=='Tm5b'),('Tm5a',src=='Tm5a'),('両方',np.isin(src,['Tm5a','Tm5b'])),('Tm16',src=='Tm16')]
else: C=[('もと',None),('Tm5b',src=='Tm5b')]+[('Tm5b>'+t,(src=='Tm5b')&(tgt==t)) for t in tgt[src=='Tm5b']]
open(out+'/names.txt','w').write('\n'.join(c[0] for c in C))
with torch.no_grad():
    for q in sys.argv[3:]:
        o=f'{out}/{q}.npz';t=time.time();i=int(q[1:])
        if os.path.exists(o): continue
        if q[0]=='p': nv=NetworkView(f'flow/0000/{i:03d}');net=nv.init_network(network=net).cuda();dec=nv.init_decoder()['flow'].eval().cuda()
        else: c=torch.load(f'new/{i:04d}/chkpts/chkpt_00021',map_location='cuda',weights_only=False);recover_network(net,c);recover_decoder({'flow':dec},c)
        p=dict(net.named_parameters())[kn];w=p.detach().clone();R=[];G=[]
        for n,m in C:
            p.copy_(w)
            if m is not None: p[torch.tensor(np.where(m)[0]).cuda()]=0.
            a=net.simulate(X,.02,initial_state=net.fade_in_state(1.0,.02,X[:,0]));R.append(torch.stack([a[:,12:30][:,:,j].relu().mean((1,2)) for j in I],1).cpu().numpy());f=dec(a);G.append(f[:,12:30].mean(1).cpu().numpy())
        p.copy_(w);np.savez(o,R=np.stack(R),flow=np.stack(G).astype('f4'),w=w[torch.tensor(np.where(src=='Tm5b')[0]).cuda()].cpu().numpy());print(q,round(time.time()-t,1),flush=True)
