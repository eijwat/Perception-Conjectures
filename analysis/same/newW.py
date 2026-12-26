"""増やした網の W。引数: 受け持ち番号 受け持ち数 保存の番号(カンマ) 網の番号...
網は公開の000の入れ物を使い、重みだけを入れかえる(配線は同じ)。"""
import sys,h5py;sys.path.insert(0,'analysis/same')
from fv import *
from flyvis.utils.chkpt_utils import recover_network,recover_decoder
torch.set_num_threads(2);w,n=map(int,sys.argv[1:3]);ck=list(map(int,sys.argv[3].split(',')));ids=list(map(int,sys.argv[4:]))
S=render([ring(l,24) for C in (48,207) for l in ([0,C,255],[255,C,0])]).expand(-1,12,-1,-1)
def W():
    a=net.simulate(S,.02,initial_state=net.fade_in_state(1.0,.02,S[:,0]));f=dec(a)
    c=rc();dy,dx=c[:,0],c[:,1];r=np.hypot(dx,dy);m=(r>=.14*r.max())&(r<=.98*r.max())
    f=f[:,6:].mean(1).numpy();t=((f[:,0]*(-dy/np.maximum(r,1))-f[:,1]*(dx/np.maximum(r,1)))[:,m]).mean(1)
    a48,a207=(t[0]-t[1])/2,(t[2]-t[3])/2;return a48,a207,(a207-a48)/2
with torch.no_grad():
    net,dec=load(0)
    if w==0: print('# 公開000',*['%.4f'%x for x in W()],flush=True)
    for i in ids[w::n]:
        p=f'data/analysis/same_new/0100/{i:04d}';it=h5py.File(p+'/chkpt_iter.h5')['data'][:];vl=h5py.File(p+'/validation/loss.h5')['data'][:]
        for k in ck:
            c=torch.load(f'{p}/chkpts/chkpt_{k:05d}',map_location='cpu',weights_only=False)
            recover_network(net,c);recover_decoder({'flow':dec},c)
            print(i,it[k]+1,'%.4f'%vl[k],*['%.5f'%x for x in W()],flush=True)
