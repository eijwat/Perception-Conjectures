import sys,os;sys.path.insert(0,'analysis/same')
from fv import *
from flyvis.utils.chkpt_utils import recover_network,recover_decoder
torch.set_num_threads(2);w,n=map(int,sys.argv[1:3]);D=np.load('data/analysis/func/stim.npz');X,X4=[torch.tensor(D['X'][list(D['names']).index(a)])[:,:,None] for a in ('speed2','speed4')]
S=render([np.full((382,382),.5)]+[ring(l,24) for C in (48,207) for l in ([0,C,255],[255,C,0])]).expand(-1,12,-1,-1);TY=[a+b for a in ('T4','T5') for b in 'abcd']
with torch.no_grad():
    net,dec=load(0);I=np.stack([net.connectome.nodes.layer_index[t][:] for t in TY]);assert I.shape==(8,721)
    for q in sys.argv[3:][w::n]:
        i=int(q[1:])
        if q[0]=='p': nv=NetworkView(f'flow/0000/{i:03d}');net=nv.init_network(network=net)
        else: recover_network(net,torch.load(f'data/analysis/same_new/0100/{i:04d}/chkpts/chkpt_00021',map_location='cpu',weights_only=False))
        r=[net.simulate(x,.02,initial_state=net.fade_in_state(1.0,.02,x[:,0]))[:,c:].clamp(min=0).mean(1).numpy()[:,I] for x,c in ((X,12),(S,6),(X4,12))]
        np.savez(f'data/analysis/func/d_{q}.npz',mov=r[0]-r[1][:1],disc=r[1][1:]-r[1][:1],mov4=r[2]-r[1][:1])
