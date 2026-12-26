"""AGE01: 網を手元で弱らせて走らせる。重みのファイルは変えない。"""
import sys;sys.path.insert(0,'analysis/designer/AGE01')
from stim import *
N_,X_,D_=build()
KEEP=['ring48o','ring48m','ring207o','ring207m','roto+','roto-','rotm+','rotm-']+[f'g_{c}_0{s}' for c in('full','slow0.03','slow0.01','slow0.003','con0.1','con0.03','con0.01') for s in '+-']+[f'move{k}' for k in range(6)]
IX=[N_.index(k) for k in KEEP]; X=X_[IX]; TD=D_[:6]; RC=rc()
def blurmat(s):   # s: 受け手の間隔を1とした広がり
    d2=((RC[:,None]-RC[None])**2).sum(-1); u=np.sqrt(np.sort(d2,1)[:,1]).min(); K=np.exp(-d2/(2*(s*u)**2)); return torch.tensor(K/K.sum(1,keepdims=True),dtype=torch.float32)
def edit(net,kind,v):
    """つながりと時定数。戻すための控えを返す"""
    s=net.edges_syn_strength.data; t=net.nodes_time_const.data; keep=(s.clone(),t.clone()); sg=net.edges_sign.data
    if kind=='tau': t.mul_(v)
    if kind=='inh': s[sg<0]*=v
    if kind=='exc': s[sg>0]*=v
    if kind=='all': s.mul_(v)
    return keep
def restore(net,keep): net.edges_syn_strength.data.copy_(keep[0]); net.nodes_time_const.data.copy_(keep[1])
def inp(x,kind,v):
    if kind=='lum': return x*v
    if kind=='con': return .5+v*(x-.5)
    if kind=='blur': return x@blurmat(v).T
    return x
@torch.no_grad()
def sim(net,dec,x,sd=None,seed=0,keepact=False):
    """sd: 細胞ごとの雑音の大きさ(電位の揺れのSD)。同じ seed なら全部の動画に同じ雑音(対の差で消える分を使う)"""
    dt=.02; out=[];act=[]
    for b in range(0,len(x),7):
        m=x[b:b+7]; st=net.fade_in_state(1.,dt,m[:,0])
        if sd is None: a=net.simulate(m,dt,initial_state=st)
        else:
            net.stimulus.zero(len(m),F); net.stimulus.add_input(m); u=net.stimulus(); g=torch.Generator().manual_seed(1000+seed); tau=net._param_api().nodes.time_const.deref() if hasattr(net._param_api().nodes.time_const,'deref') else net._param_api().nodes.time_const[:]
            n=torch.randn((1,F,u.shape[-1]),generator=g)*sd*torch.sqrt(2*torch.clamp(tau,min=dt)/dt); a=net.forward(u+n,dt,st)
        out.append(dec(a)[:,CUT:].mean(1))
        if keepact: act.append(a[:,CUT:])
    f=torch.cat(out); return (f,torch.cat(act)) if keepact else f
def measure(f):
    T=tang(f[:,None].repeat(1,11,1,1)); q=dict(zip(KEEP,T)); o={k:float(v) for k,v in q.items()}
    o['W']=((q['ring207o']-q['ring207m'])-(q['ring48o']-q['ring48m']))/4; o['rot']=(q['roto+']-q['roto-']+q['rotm+']-q['rotm-'])/4
    for c in('full','slow0.03','slow0.01','slow0.003','con0.1','con0.03','con0.01'): o[c]=(q[f'g_{c}_0+']-q[f'g_{c}_0-'])/2
    r=np.hypot(*RC.T); ok=r<=.8*r.max(); g=[];co=[]
    for k in range(6):
        e=f[KEEP.index(f'move{k}')].numpy()[:,ok]; w=np.array([TD[k][1],TD[k][0]])*np.array([SX,SY]); p=w@e; g.append(p.mean()); co.append((p/(np.hypot(*e)+1e-12)).mean())
    o['gain']=float(np.mean(g)); o['cos']=float(np.mean(co)); return o
SX,SY=1.,-1.    # 流れの符号の約束。3網の弱らせない時に cos が .90〜.95 になる向き
