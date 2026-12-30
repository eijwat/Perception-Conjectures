"""人の表(実験3の13組)と同じ灰色の4段の円盤(黒・g1・白・g2 を12回。24回だと1本の帯が目の粒より細い)への、網の回転の答え。鏡の円盤との差の半分。
引数: 受け持ち 数 網...(n4 / p0)。出力 data/analysis/age02/map/<網>.npy (組13)"""
import sys,os;sys.path[:0]=['analysis/same','analysis/designer/AGE02']
from fv import *
from flyvis.utils.chkpt_utils import recover_network,recover_decoder
G=[(0,.37),(0,1),(.13,.2),(.13,.37),(.13,.62),(.167,.833),(.26,.37),(.333,.667),(.38,.87),(.63,.74),(.63,.87),(.63,1),(.85,.87)]
def stim():
    o=[]
    for a,b in G: l=[0,a*255,255,b*255]*12;o+=[ring(l,1),ring(l[::-1],1)]
    return render(o).expand(-1,12,-1,-1)
@torch.no_grad()
def go(net,dec,S):
    f=torch.cat([dec(net.simulate(S[b:b+4],.02,initial_state=net.fade_in_state(1.,.02,S[b:b+4][:,0])))[:,6:].mean(1) for b in range(0,len(S),4)]);t=tang(f[:,None].expand(-1,11,-1,-1)).reshape(len(G),2);return (t[...,0]-t[...,1])/2
if __name__=='__main__':
    torch.set_num_threads(1);w,n=map(int,sys.argv[1:3]);S=stim();net,dec=load(0)
    for q in sys.argv[3:][w::n]:
        out=f'data/analysis/age02/map/{q}.npy';i=int(q[1:])
        if os.path.exists(out): continue
        if q[0]=='p': net,dec=load(i)
        else: c=torch.load(f'data/analysis/same_new/0100/{i:04d}/chkpts/chkpt_00021',map_location='cpu',weights_only=False);recover_network(net,c);recover_decoder({'flow':dec},c)
        np.save(out,go(net,dec,S));print(q,flush=True)
