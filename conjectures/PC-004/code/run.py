"""引数: 受け持ち 数 網...(n4 = 増やした網の4番、p0 = 公開の0番)。平均の流れを保存(turn は後ろ6コマ、ほかは12コマ目から)。"""
import sys,os,time;sys.path.insert(0,'analysis/same')
from fv import *
from flyvis.utils.chkpt_utils import recover_network,recover_decoder
torch.set_num_threads(2);w,n=map(int,sys.argv[1:3]);D=np.load('data/analysis/func/stim.npz');X=torch.tensor(D['X']);nm=list(D['names']);K=len(nm)
net=None
with torch.no_grad():
    net,dec=load(0)
    for q in sys.argv[3:][w::n]:
        out=f'data/analysis/func/{q}.npy';t=time.time()
        if os.path.exists(out): continue
        i=int(q[1:])
        if q[0]=='p': nv=NetworkView(f'flow/0000/{i:03d}');net=nv.init_network(network=net);dec=nv.init_decoder()['flow'];dec.eval()
        else: c=torch.load(f'data/analysis/same_new/0100/{i:04d}/chkpts/chkpt_00021',map_location='cpu',weights_only=False);recover_network(net,c);recover_decoder({'flow':dec},c)
        F=np.zeros((K,6,2,721),'f4')
        for k in range(K):
            x=X[k][:,:,None];f=dec(net.simulate(x,.02,initial_state=net.fade_in_state(1.0,.02,x[:,0])));F[k]=f[:,(26 if nm[k]=='turn' else 12):].mean(1).numpy()
        np.save(out,F);print(q,round(time.time()-t,1),flush=True)
