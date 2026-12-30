"""組12の蛇・鏡・交互の円盤を、公開50個(p)と増やした80個(n)に見せる。引数: 受け持ち 数。網ごとに保存。"""
import sys,os,h5py;sys.path.insert(0,'analysis/same')
from fv import *
from flyvis.utils.chkpt_utils import recover_network,recover_decoder
torch.set_num_threads(2);w,n=map(int,sys.argv[1:3]);B=[0,64,255,192];N=12
S=render([ring(s,1,phase=ph*720/N) for ph in (0,1/3,2/3) for s in (B*N,B[::-1]*N,(B+B[::-1])*(N//2))]).expand(-1,12,-1,-1)
J=[('p',i) for i in range(50)]+[('n',i) for i in list(range(4,64))+list(range(64,88))]
os.makedirs('data/analysis/func/flip12',exist_ok=True)
with torch.no_grad():
    net0,dec0=load(0)
    for k,i in [j for j in J if not(j[0]=='n' and 40<=j[1]<44)][w::n]:
        q=f'data/analysis/func/flip12/{k}{i:02d}.npy'
        if os.path.exists(q): continue
        if k=='p': net,dec=load(i)
        else:
            net,dec=net0,dec0;p=f'data/analysis/same_new/0100/{i:04d}';it=h5py.File(p+'/chkpt_iter.h5')['data'][:];c=len(it)-1;assert it[c]+1==100092
            z=torch.load(f'{p}/chkpts/chkpt_{c:05d}',map_location='cpu',weights_only=False);recover_network(net,z);recover_decoder({'flow':dec},z)
        np.save(q,dec(net.simulate(S,.02,initial_state=net.fade_in_state(1.0,.02,S[:,0])))[:,6:].mean(1).numpy())
