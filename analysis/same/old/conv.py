"""FlyVis の一段を六角格子の畳みこみに書きかえ、もとの計算と同じ答えかを確かめ、速さを測る。"""
import time,torch,numpy as np,warnings,logging;warnings.filterwarnings('ignore');logging.disable(50)
import flyvis,torch.nn.functional as F
from flyvis.network import Network
net=Network();c=net.connectome;s=lambda x:np.array([t.decode() if isinstance(t,bytes) else str(t) for t in x[:]])
nt=s(c.nodes.type);u=c.nodes.u[:];v=c.nodes.v[:];n=len(nt);src=net._source_indices.cpu().numpy();tgt=net._target_indices.cpu().numpy()
types=list(dict.fromkeys(nt));ti={t:i for i,t in enumerate(types)};tt=np.array([ti[t] for t in nt]);R=15;S=2*R+1
p=net._param_api();w=p.edges.weight.detach().cpu().numpy()
du=u[src]-u[tgt];dv=v[src]-v[tgt];K=int(max(abs(du).max(),abs(dv).max()));print('辺',len(src),'種類',len(types),'最大の腕',K,'細胞',n)
cnt=np.array([(tt==i).sum() for i in range(len(types))]);print('721でない種類',[(types[i],cnt[i]) for i in range(len(types)) if cnt[i]!=721])
ker=np.zeros((len(types),len(types),2*K+1,2*K+1),'f4');ker[tt[tgt],tt[src],du+K,dv+K]=w
back=ker[tt[tgt],tt[src],du+K,dv+K];print('同じ種類・同じずれなら同じ重みか',np.abs(back-w).max())
mask=torch.zeros(S,S);mask[u[tt==ti['L1']]+R,v[tt==ti['L1']]+R]=1
loc=torch.tensor(tt*S*S+(u+R)*S+(v+R));ker=torch.tensor(ker)
a=torch.rand(4,n)
ref=torch.zeros(4,n).index_add_(1,net._target_indices,a[:,net._source_indices]*p.edges.weight.detach())
g=torch.zeros(4,len(types)*S*S);g[:,loc]=a;o=F.conv2d(g.view(4,-1,S,S),ker,padding=K).reshape(4,-1)[:,loc];print('もとの和とのずれ 最大',float((o-ref).abs().max()),'和の大きさ',float(ref.abs().mean()))
def bench(N,B,amp):
    k=ker.repeat(N,1,1,1).clone().requires_grad_();T=len(types);x=torch.rand(B,N*T,S,S)
    def f():
        with torch.autocast('cuda',torch.bfloat16 if amp else torch.float32,enabled=amp):
            y=x
            for _ in range(19): y=(y+.3*(-y+F.conv2d(torch.relu(y),k,padding=K,groups=N)))*mask
            l=(y.float()**2).mean()
        l.backward()
    f();torch.cuda.synchronize();t=time.time()
    for _ in range(3): f()
    torch.cuda.synchronize();return round((time.time()-t)/3*1000/N,1)
for N in (1,8,16):
    for amp in (0,1):
        try:print('網',N,'半精度',amp,'1網あたり ms',bench(N,4,bool(amp)),'メモリGB',round(torch.cuda.max_memory_allocated()/2**30,1),flush=True)
        except Exception as e: print(N,amp,'だめ',str(e)[:80])
