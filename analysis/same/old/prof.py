import time,torch,warnings,logging;warnings.filterwarnings('ignore');logging.disable(50)
import flyvis
from flyvis.network import Network
net=Network();E=len(net._source_indices);print('辺',E,'細胞',net.n_nodes,'調整する値',sum(p.numel() for p in net.parameters() if p.requires_grad))
src,tgt=net._source_indices,net._target_indices;n=net.n_nodes
def T(f,k=6):
    f();torch.cuda.synchronize();t=time.time()
    for _ in range(k): f()
    torch.cuda.synchronize();return round((time.time()-t)/k*1000,1)
for B in (4,16,64):
    st=net.steady_state(t_pre=.1,dt=.02,batch_size=B)
    x=torch.rand(B,19,1,721)
    def step():
        net.stimulus.zero(B,19);net.stimulus.add_input(x);a=net(net.stimulus(),.02,state=st);(a**2).mean().backward()
    print('束',B,'1回 ms',T(step),flush=True)
    # 同じ計算を疎行列で
    w=torch.rand(E,requires_grad=True);tau=.1
    order=torch.argsort(tgt*n+src);c=src[order];crow=torch.zeros(n+1,dtype=torch.long).scatter_add_(0,tgt+1,torch.ones_like(tgt)).cumsum(0)
    v0=torch.rand(n,B)
    def sp():
        W=torch.sparse_csr_tensor(crow,c,w[order],(n,n));v=v0
        for _ in range(19): v=v+tau*(-v+W@torch.relu(v))
        (v**2).mean().backward()
    try: print('   疎行列 ms',T(sp),flush=True)
    except Exception as e: print('   疎行列 だめ',str(e)[:150])
