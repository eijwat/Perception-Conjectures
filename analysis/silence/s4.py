"""55番。引数: 出す所 網...。型を1つずつ止め、T4・T5 の矢印の和を記録。"""
import warnings;warnings.filterwarnings('ignore')
import sys,os,time,logging,torch,numpy as np;logging.disable(logging.WARNING)
import flyvis
from flyvis.network import NetworkView
from flyvis.utils.chkpt_utils import recover_network,recover_decoder
Z=np.load('s4_stim.npz');X=torch.tensor(Z['X']).cuda()[:,:,None];out=sys.argv[1];os.makedirs(out,exist_ok=True)
nv=NetworkView('flow/0000/000');net=nv.init_network();dec=nv.init_decoder()['flow'];net.eval();net.cuda();dec.cuda()
d=lambda x:np.array([t.decode() if isinstance(t,bytes) else str(t) for t in x[:]]);nd=net.connectome.nodes;ty=d(nd.type);T=list(dict.fromkeys(ty))
O=[f'T{a}{b}' for a in (4,5) for b in 'abcd'];I=torch.tensor(np.stack([np.where(ty==o)[0] for o in O])).cuda()
u,v=nd.u[:][ty=='T4a'],nd.v[:][ty=='T4a'];ru,rv=nd.u[:][ty=='R1'],nd.v[:][ty=='R1'];rc=Z['rc'];pos={(a,b):i for i,(a,b) in enumerate(zip(ru,rv))};cc=rc[[pos[(a,b)] for a,b in zip(u,v)]];cy,cx=cc[:,0],cc[:,1];r=np.hypot(cx,cy)
M=torch.tensor((r>=.35*r.max())&(r<=.98*r.max())).cuda();C=torch.tensor(r<.9*r.max()).cuda();t_=torch.tensor(np.stack([-cy,cx])/np.maximum(r,1)).float().cuda();ang=torch.tensor(np.radians(np.arange(6)*60+10)).float().cuda();D=torch.stack([ang.cos(),ang.sin()])
kn=[k for k,_ in net.named_parameters() if 'syn_strength' in k][0];KY=net.edge_params.syn_strength.keys;src=np.array([str(k[0]) for k in KY]);tgt=np.array([str(k[1]) for k in KY])
c3=src=='C3';L12=np.isin(tgt,['L1','L2']);CO=[('—',src=='なし'),('C3',c3),('C3>L1',c3&(tgt=='L1')),('C3>L2',c3&(tgt=='L2')),('C3>L1+L2',c3&L12),('C3>L1L2以外',c3&~L12)]+[('C3>'+t,c3&(tgt==t)) for t in tgt[c3&~L12]]+[('Mi15',src=='Mi15'),('Mi15>C3',(src=='Mi15')&(tgt=='C3')),('Mi15>Mi4',(src=='Mi15')&(tgt=='Mi4'))]
ed=net.connectome.edges;es,et,sg=d(ed.source_type),d(ed.target_type),ed.sign[:];open('s4_sign.txt','w').write('\n'.join(f'{a}>{b} {set(sg[(es==a)&(et==b)].tolist())}' for a in ('C3','C2','Mi15') for b in tgt[src==a]));open(out+'/types.txt','w').write('\n'.join(c[0] for c in CO))
def act():
    a=[];
    for b in range(0,len(X),36): x=X[b:b+36];y=net.simulate(x,.02,initial_state=net.fade_in_state(1.0,.02,x[:,0]));a.append(torch.stack([y[:,12:30][:,:,j].relu().mean(1) for j in I],1))
    return torch.cat(a)                     # 図,8,721
with torch.no_grad():
    for q in sys.argv[2:]:
        o=f'{out}/{q}.npz';t=time.time();i=int(q[1:])
        if os.path.exists(o): continue
        if q[0]=='p': nv=NetworkView(f'flow/0000/{i:03d}');net=nv.init_network(network=net).cuda()
        else: c=torch.load(f'new/{i:04d}/chkpts/chkpt_00021',map_location='cuda',weights_only=False);recover_network(net,c)
        p=dict(net.named_parameters())[kn];w=p.detach().clone();S=[];Mo=[];A=[]
        for k,(n,mk) in enumerate(CO):
            p.copy_(w)
            if k: p[torch.tensor(np.where(mk)[0]).cuda()]=0.
            a=act()
            if k==0: m=a[15:21][:,:,C].mean(2);P=torch.einsum('dk,xd->xk',m,D);sel=P.norm(dim=0)/m.sum(0).clamp_min(1e-9);P=P/P.norm(dim=0).clamp_min(1e-9)
            tw=torch.einsum('xk,xn->kn',P,t_);S.append(torch.einsum('skn,kn->skn',a[:9],tw)[:,:,M].mean(2).cpu().numpy())
            e=torch.einsum('xk,xd->kd',P,D);Mo.append(torch.stack([a[9+6*g:15+6*g][:,:,C].mean(2)*e.T for g in range(4)]).mean(1).cpu().numpy());A.append(a[:,:,C].mean(2).cpu().numpy())
        p.copy_(w);np.savez(o,S=np.stack(S),M=np.stack(Mo),A=np.stack(A),pref=P.cpu().numpy(),sel=sel.cpu().numpy());print(q,round(time.time()-t,1),flush=True)
