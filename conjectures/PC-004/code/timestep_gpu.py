"""55番。引数: 出す所 網...。蛇9枚と動き24枚を、20ms と 5ms きざみで。読み出しの流れ場を保存。"""
import warnings;warnings.filterwarnings('ignore')
import sys,os,time,logging,torch,numpy as np;logging.disable(logging.WARNING)
import flyvis
from flyvis.network import NetworkView
from flyvis.utils.chkpt_utils import recover_network,recover_decoder
X=torch.tensor(np.load('s2_stim.npz')['X']).cuda()[:,:,None];out=sys.argv[1];os.makedirs(out,exist_ok=True)
nv=NetworkView('flow/0000/000');net=nv.init_network();dec=nv.init_decoder()['flow'];net.eval();net.cuda();dec.eval();dec.cuda()
with torch.no_grad():
    for q in sys.argv[2:]:
        o=f'{out}/{q}.npy';t=time.time();i=int(q[1:])
        if os.path.exists(o): continue
        if q[0]=='p': nv=NetworkView(f'flow/0000/{i:03d}');net=nv.init_network(network=net).cuda();dec=nv.init_decoder()['flow'].eval().cuda()
        else: c=torch.load(f'new/{i:04d}/chkpts/chkpt_00021',map_location='cuda',weights_only=False);recover_network(net,c);recover_decoder({'flow':dec},c)
        R=[]
        for k in (1,4):
            dt=.02/k;r=[]
            for b in range(0,33,11): x=X[b:b+11].repeat_interleave(k,1);y=net.simulate(x,dt,initial_state=net.fade_in_state(1.0,dt,x[:,0]))[:,k-1::k][:,10:];r.append(dec(y).mean(1))
            R.append(torch.cat(r).cpu().numpy())
        np.save(o,np.stack(R).astype('f4'));print(q,round(time.time()-t,1),flush=True)
