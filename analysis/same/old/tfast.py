import time,torch,warnings,logging;warnings.filterwarnings('ignore');logging.disable(50)
import flyvis;from flyvis.network import Network
from fast import *
net=Network()
print([n for n,_ in net.named_parameters()],[n for n in vars(net) if 'idx' in n or 'ind' in n],[n for n,_ in net.named_buffers()])
f=Fast(net);x=torch.rand(4,19,1,721);st=net.steady_state(t_pre=.5,dt=.02,batch_size=4,value=.5);net.stimulus.zero(4,19);net.stimulus.add_input(x);S=net.stimulus()
c=torch.randn(4,19,net.n_nodes);G=[]
for h in (lambda:net(S,.02,state=st),lambda:f(S,.02,state=st)):
    net.zero_grad();a=h();(a*c).mean().backward();G.append((a.detach(),{n:p.grad.clone() for n,p in net.named_parameters() if p.grad is not None}))
    torch.cuda.synchronize();t=time.time()
    for _ in range(8): h().mean().backward()
    torch.cuda.synchronize();print('前+後 ms',round((time.time()-t)/8*1000,1))
print('答えのずれ',float((G[0][0]-G[1][0]).abs().max()),'大きさ',float(G[0][0].abs().mean()));[print(n,'勾配のずれ',float((G[0][1][n]-G[1][1][n]).abs().max()),'大きさ',float(G[0][1][n].abs().max())) for n in G[0][1]]
