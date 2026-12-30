"""AGE02 の測定(CPU)。引数: 受け持ち 数 保存ファイル...(p0 の形なら公開の網の0番=出発点)。出力 <保存ファイル>.m.npz、出発点は data/analysis/age02/base/<番号>.npz
 測るもの: AGE01 と同じ図(W、遅い、薄い、回転、模様)、人の表の13組(netmap.py)、4つの明るさの蛇・鏡・交互にひっくり返した対照(analysis/func/flip.py と同じ図)、速さ2の流れ(FUNC1 の stim.npz)"""
import sys,os;sys.path[:0]=['analysis/same','analysis/designer/AGE02','analysis/designer/AGE01']
from lib import *
import netmap
torch.set_num_threads(1)
B=[0,64,255,192]
def flips():
    o=[]
    for N in (18,12):
        for ph in (0,1/3,2/3):
            for s in (B*N,B[::-1]*N,(B+B[::-1])*(N//2)): o.append(ring(s,1,phase=ph*720/N))
    return render(o).expand(-1,12,-1,-1)
@torch.no_grad()
def still(net,dec,S): return torch.cat([dec(net.simulate(S[b:b+6],.02,initial_state=net.fade_in_state(1.,.02,S[b:b+6][:,0])))[:,6:].mean(1) for b in range(0,len(S),6)]).numpy()
def one(net,dec,F,M,V):
    d=measure(sim(net,dec,X));f=still(net,dec,F)
    with torch.no_grad(): v=dec(net.simulate(V,.02,initial_state=net.fade_in_state(1.,.02,V[:,0])))[:,12:].mean(1).numpy()
    return dict({k:float(d[k]) for k in d},map=netmap.go(net,dec,M),flip=f.reshape(2,3,3,2,-1),speed2=v)
if __name__=='__main__':
    w,n=map(int,sys.argv[1:3]);F=flips();M=netmap.stim();D=np.load('data/analysis/func/stim.npz');V=torch.tensor(D['X'][list(D['names']).index('speed2')])[:,:,None];os.makedirs('data/analysis/age02/base',exist_ok=True)
    for q in sys.argv[3:][w::n]:
        pub=q[0]=='p' and q[1:].isdigit();i=int(q[1:]) if pub else int(os.path.basename(q)[:3]);out=f'data/analysis/age02/base/{i:03d}.npz' if pub else q+'.m.npz'
        if os.path.exists(out): continue
        net,dec=load(i)
        e={}
        if not pub: ck=torch.load(q,map_location='cpu',weights_only=False);net.load_state_dict(ck['net']);e=dict(e_slow=ck['log'][-1]['遅い'],e_norm=ck['log'][-1]['ふつう'])
        np.savez(out,**one(net,dec,F,M,V),**e);print(q,flush=True)
