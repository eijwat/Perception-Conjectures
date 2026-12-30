"""AGE02: 公開の網の学習の続き。引数: 網の番号 条件 回数
  warm : ふつうの映像で回数ぶん学び、全条件に共通の出発点を作る
  A1 A2: ふつう(A2 は順番と雑音の種だけ違う)   S: 1/4の速さ   T: 4本に3本を1コマで止め、その正解は0   C: コントラスト1/2
  A1x A2x: A1・A2 をそのまま続ける   R: S の終わりから、ふつうの映像に戻す(種は A1x と同じ)
変えないもの: 公開の重みのファイル、もとの映像。読み出し部分は固定。活動への罰は切ったまま(25万回目の続きとみなす)。学習率 5e-6 で一定。
もとの solver.py とそろえたもの: 束4本、1周ごとに灰色で落ち着かせ直す、Adam、誤差の式。画像の変化(augmentation)は MultiTaskSintel の物をそのまま使う。
環境変数: LR(学習率)、RUN(出力のフォルダー名)、EVERY(検証の間隔)。出力 data/analysis/age02/<RUN>/<網>_<条件>_<回数>.pt(最後の3区切り)"""
import sys,os,time
import warnings;warnings.filterwarnings('ignore')
import logging;logging.disable(logging.WARNING)
import numpy as np,torch
from flyvis.network import NetworkView
from flyvis.datasets.sintel import MultiTaskSintel
from flyvis.task.objectives import l2norm
O='data/analysis/age02/';LR=float(os.environ.get('LR','5e-6'));DIR=O+os.environ.get('RUN','run')+'/'
VAL='ambush_2 bamboo_1 bandage_1 cave_4 market_2 mountain_1'.split()        # もとの分け方(original_split)
class Clips(MultiTaskSintel):
    """もとの augmentation だけを借りる。映像は clips.npz から。"""
    def __init__(s,cond,names,Z,train=True):
        A=object.__setattr__
        for k,v in dict(tasks=['flow'],data_keys=['lum','flow'],interpolate=True,n_frames=19,dt=.02,all_frames=False,resampling=True,extent=15,p_flip=.5,p_rot=.5,contrast_std=.2,brightness_std=.1,gaussian_white_noise=.08,gamma_std=None,random_temporal_crop=True,flip_axes=[0,1,2,3],fix_augmentation_params=False).items(): A(s,k,v)
        s.init_augmentation();A(s,'_augmentations_are_initialized',True);s.augment=train;A(s,'cond',cond);c='s' if cond=='S' else 'a';T=lambda a:torch.tensor(a,dtype=torch.float32)
        q=[dict(lum=T(Z[f'{c}_{n}_lum']),flow=T(Z[f'{c}_{n}_flow'])) for n in names]
        if cond=='C':
            for x in q: m=x['lum'].mean();x['lum']=m+.5*(x['lum']-m)
        A(s,'cached_sequences',q);A(s,'g',np.random.default_rng(0))
    def __len__(s): return len(s.cached_sequences)
    def get(s,k):
        d=s.cached_sequences[k]
        if s.cond=='T' and s.g.random()<.75: f=int(s.g.integers(len(d['lum'])));d=dict(lum=d['lum'][f:f+1].expand(len(d['lum']),-1,-1),flow=torch.zeros_like(d['flow']))
        return s.apply_augmentation(d)
stack=lambda L:{k:torch.stack([x[k] for x in L]) for k in L[0]}
def names(Z):
    a=[f'{s}_{j}' for s in Z['scenes'] for j in range(3)];v=[n for n in a if n[:-2] in VAL];return [n for n in a if n not in v],v
def step0(net,b): return net.steady_state(t_pre=.5,dt=.02,batch_size=b,value=.5)
def fwd(net,dec,d,st): net.stimulus.zero(*d['lum'].shape[:2]);net.stimulus.add_input(d['lum']);return dec(net(net.stimulus(),.02,state=st))
@torch.no_grad()
def test(net,dec,D):
    net.eval();dec.eval();st=step0(net,1);e=[float(l2norm(fwd(net,dec,stack([D.get(k)]),st),stack([D.get(k)])['flow'])) for k in range(len(D))];net.train();dec.train();return round(float(np.mean(e)),4)
def source(i,cond):
    src={'warm':None,'A1x':'A1','A2x':'A2','R':'S'}.get(cond,'warm')
    if not src: return None
    f=[x for x in os.listdir(DIR) if x.startswith(f'{i:03d}_{src}_') and x.endswith('.pt')];assert f,f'{src} がまだない';return DIR+max(f,key=lambda x:int(x.split('_')[2][:-3]))
def main(i,cond,N,every=1000):
    os.makedirs(DIR,exist_ok=True);out=f'{DIR}{i:03d}_{cond}_{N}.pt'
    if os.path.exists(out) or os.path.exists(out+'.exploded'): return print(out,'もうある')
    nv=NetworkView(f'flow/0000/{i:03d}');net=nv.init_network();dec=nv.init_decoder()['flow'];[p.requires_grad_(False) for p in dec.parameters()]
    opt=torch.optim.Adam([p for p in net.parameters() if p.requires_grad],lr=LR);seed={'warm':1,'A2':12,'A2x':22,'A1x':21,'R':21}.get(cond,11)*1000+i;torch.manual_seed(seed);np.random.seed(seed);f=source(i,cond)
    if f:
        c=torch.load(f,map_location='cpu',weights_only=False);net.load_state_dict(c['net']);opt.load_state_dict(c['opt'])
        for g in opt.param_groups: g['lr']=LR
    Z=np.load(O+'clips.npz');tr,va=names(Z);D=Clips(cond if cond in 'STC' else 'A',tr,Z);D.g=np.random.default_rng(seed);V=dict(ふつう=Clips('A',va,Z,False),遅い=Clips('S',va,Z,False))
    net.train();dec.train();it=0;L=[];log=[dict(it=0,**{k:test(net,dec,v) for k,v in V.items()})];t=time.time();print(i,cond,f,'検証の誤差',log[0],flush=True)
    while it<N:
        st=step0(net,4);o=torch.randperm(len(D),device=torch.get_default_device(),generator=None).tolist()
        for b in range(len(D)//4):
            d=stack([D.get(k) for k in o[4*b:4*b+4]]);opt.zero_grad();l=l2norm(fwd(net,dec,d,st),d['flow']);l.backward();opt.step();L.append(float(l));it+=1
            if not np.isfinite(L[-1]): print(i,cond,'発散',it,flush=True);open(out+'.exploded','w').write(str(it));return
            if it%every==0 or it==N:
                log.append(dict(it=it,**{k:test(net,dec,v) for k,v in V.items()}));print(i,cond,it,log[-1],'分',round((time.time()-t)/60,1),flush=True)
                if it>N-3*every or cond=='warm' and it==N: torch.save(dict(net={k:v.detach().cpu().clone() for k,v in net.state_dict().items()},opt=opt.state_dict(),log=log,loss=L,it=it,cond=cond,lr=LR,seed=seed),f'{DIR}{i:03d}_{cond}_{it}.pt')
            if it>=N: break
if __name__=='__main__': main(int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(os.environ.get('EVERY','1000')))
