"""55番で走らせる。図を全部の網に見せ、5コマごとの平均の流れを保存。引数: 図のファイル 出す所 網..."""
import warnings;warnings.filterwarnings('ignore')
import sys,os,time,logging,torch,numpy as np;logging.disable(logging.WARNING)
import flyvis
from flyvis.network import NetworkView
from flyvis.utils.chkpt_utils import recover_network,recover_decoder
D=np.load(sys.argv[1]);X=torch.tensor(D['X']).cuda()[:,:,None];os.makedirs(sys.argv[2],exist_ok=True)
nv=NetworkView('flow/0000/000');net=nv.init_network();dec=nv.init_decoder()['flow'];net.eval();dec.eval();net.cuda();dec.cuda()
with torch.no_grad():
    for q in sys.argv[3:]:
        o=f'{sys.argv[2]}/{q}.npy';t=time.time();i=int(q[1:])
        if os.path.exists(o): continue
        if q[0]=='p': nv=NetworkView(f'flow/0000/{i:03d}');net=nv.init_network(network=net).cuda();dec=nv.init_decoder()['flow'].eval().cuda()
        else: c=torch.load(f'new/{i:04d}/chkpts/chkpt_00021',map_location='cuda',weights_only=False);recover_network(net,c);recover_decoder({'flow':dec},c)
        R=[]
        for b in range(0,len(X),12):
            x=X[b:b+12].repeat_interleave(4,1);f=dec(net.simulate(x,.005,initial_state=net.fade_in_state(1.0,.005,x[:,0]))[:,3::4]);n,T=f.shape[:2];R.append(f.reshape(n,T//5,5,2,721).mean(2).cpu().numpy())
        np.save(o,np.concatenate(R));print(q,round(time.time()-t,1),flush=True)
