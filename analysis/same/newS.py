"""並んだ円盤と、帯をかきまぜた10枚。引数: 受け持ち番号 受け持ち数。最後の保存だけ。"""
import sys,h5py;sys.path.insert(0,'analysis/same')
from fv import *
from flyvis.utils.chkpt_utils import recover_network,recover_decoder
torch.set_num_threads(2);w,n=map(int,sys.argv[1:3]);ids=list(range(4,24))+list(range(44,64))
g=np.random.default_rng(20261228);P=[np.arange(72)]+[g.permutation(72) for _ in range(10)]
ims=[]
for p in P:
    for C in (48,207):
        l=np.tile([0,C,255],24)[p];ims+=[ring(l,1),ring(l[::-1],1)]
S=render(ims).expand(-1,12,-1,-1);c=rc();dy,dx=c[:,0],c[:,1];r=np.hypot(dx,dy);m=(r>=.14*r.max())&(r<=.98*r.max())
with torch.no_grad():
    net,dec=load(0)
    def go():
        o=[]
        for b in range(0,44,11):
            X=S[b:b+11];o.append(dec(net.simulate(X,.02,initial_state=net.fade_in_state(1.0,.02,X[:,0])))[:,6:].mean(1).numpy())
        f=np.concatenate(o);t=((f[:,0]*(-dy/np.maximum(r,1))-f[:,1]*(dx/np.maximum(r,1)))[:,m]).mean(1).reshape(11,2,2);return (t[:,:,0]-t[:,:,1])/2
    if w==0: np.save('data/analysis/same_new/S_pub000.npy',go())
    for i in ids[w::n]:
        p=f'data/analysis/same_new/0100/{i:04d}';it=h5py.File(p+'/chkpt_iter.h5')['data'][:];k=len(it)-1;assert it[k]+1==100092
        c0=torch.load(f'{p}/chkpts/chkpt_{k:05d}',map_location='cpu',weights_only=False);recover_network(net,c0);recover_decoder({'flow':dec},c0)
        np.savez(f'data/analysis/same_new/S{i:04d}.npz',A=go(),loss=h5py.File(p+'/validation/loss.h5')['data'][k])
