"""55番。引数: 出す所 網...。蛇9枚と動き24枚を、20ms と 5ms きざみで。読み出しの流れ場を保存。"""
import warnings;warnings.filterwarnings('ignore')
import sys,os,time,logging,torch,numpy as np;logging.disable(logging.WARNING)
import flyvis
from flyvis.network import NetworkView
from flyvis.utils.chkpt_utils import recover_network,recover_decoder
X=torch.tensor(np.load('s2_stim.npz')['X'][:21]).cuda()[:,:,None];out=sys.argv[1];os.makedirs(out,exist_ok=True)
nv=NetworkView('flow/0000/000');net=nv.init_network();dec=nv.init_decoder()['flow'];net.eval();net.cuda();dec.eval();dec.cuda()
NT=[str(k[0]) if isinstance(k,(tuple,list)) else str(k) for k in net.node_params.bias.keys];ME=[i for i,k in enumerate(net.edge_params.syn_strength.keys) if (str(k[0]),str(k[1]))==('Mi15','Mi4')];assert len(ME)==1 and NT.count('Tm3')==1
with torch.no_grad():
    for q in sys.argv[2:]:
        o=f'{out}/{q}.npy';t=time.time();i=int(q[1:])
        if os.path.exists(o): continue
        if q[0]=='p': nv=NetworkView(f'flow/0000/{i:03d}');net=nv.init_network(network=net).cuda();dec=nv.init_decoder()['flow'].eval().cuda()
        else: c=torch.load(f'new/{i:04d}/chkpts/chkpt_00021',map_location='cuda',weights_only=False);recover_network(net,c);recover_decoder({'flow':dec},c)
        SD={'Tm3': 0.16643188893795013, 'Mi1': 0.2847519814968109, 'Tm1': 0.25309187173843384, 'Tm16': 0.2420610636472702};P=dict(net.named_parameters());bi=P['nodes_bias'];sy=P['edges_syn_strength'];b0,s0=bi.detach().clone(),sy.detach().clone();R=[]
        for w,v in [('',0)]+[(t,g) for t in SD for g in (1,-1)]+[('M',1.5),('M',.5)]:
            bi.copy_(b0);sy.copy_(s0)
            if w in SD: bi[NT.index(w)]+=v*SD[w]
            if w=='M': sy[ME]*=v
            r=[]
            for b in range(0,21,11): x=X[b:b+11].repeat_interleave(4,1);y=net.simulate(x,.005,initial_state=net.fade_in_state(1.0,.005,x[:,0]))[:,3::4][:,10:];r.append(dec(y).mean(1))
            R.append(torch.cat(r).cpu().numpy())
        bi.copy_(b0);sy.copy_(s0)
        np.save(o,np.stack(R).astype('f4'));print(q,round(time.time()-t,1),flush=True)
