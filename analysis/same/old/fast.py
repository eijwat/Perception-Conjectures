"""FlyVis の前向き・後ろ向きを、種類×ずれの束(tap)でまとめて速くする。値の持ち方はもとのまま。"""
import torch,numpy as np
class Syn(torch.autograd.Function):
    @staticmethod
    def forward(ctx,x,w,m):       # x: (B,種類,722) 最後の列は0。y: (B,種類,721)
        B=x.shape[0];g=x.reshape(B,-1)[:,m.fi].view(B,m.k,721);ctx.m=m;ctx.save_for_backward(g,w)
        return torch.zeros(B,m.T,721).index_add_(1,m.tt,g*w[None,:,None])
    @staticmethod
    def backward(ctx,gy):
        g,w=ctx.saved_tensors;m=ctx.m;B=gy.shape[0]
        gw=(g*gy[:,m.tt]).sum((0,2))
        z=torch.cat([gy,gy.new_zeros(B,m.T,1)],2).reshape(B,-1)[:,m.bi].view(B,m.k,721)
        gx=gy.new_zeros(B,m.T,721).index_add_(1,m.st,z*w[None,:,None])
        return torch.cat([gx,gx.new_zeros(B,m.T,1)],2),gw,None
class M: pass
class Fast:
    def __init__(s,net):
        s.net=net;c=net.connectome;d=lambda x:np.array([t.decode() if isinstance(t,bytes) else str(t) for t in x[:]])
        nt=d(c.nodes.type);u,v=c.nodes.u[:],c.nodes.v[:];src=net._source_indices.cpu().numpy();tgt=net._target_indices.cpu().numpy()
        ty=list(dict.fromkeys(nt));tid=np.array([{t:i for i,t in enumerate(ty)}[t] for t in nt]);T=len(ty)
        full=np.where(tid==[ (tid==i).sum() for i in range(T)].index(721))[0];col={(a,b):i for i,(a,b) in enumerate(zip(u[full],v[full]))};cu,cv=u[full],v[full]
        co=np.array([col[(a,b)] for a,b in zip(u,v)]);key=np.stack([tid[tgt],tid[src],u[src]-u[tgt],v[src]-v[tgt]],1)
        U,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();k=len(U)
        fi=U[:,1,None]*722+np.array([[col.get((a+x[2],b+x[3]),721) for a,b in zip(cu,cv)] for x in U])
        bi=U[:,0,None]*722+np.array([[col.get((a-x[2],b-x[3]),721) for a,b in zip(cu,cv)] for x in U])
        m=s.m=M();m.k,m.T=k,T;m.fi=torch.tensor(fi.ravel());m.bi=torch.tensor(bi.ravel());m.tt=torch.tensor(U[:,0]);m.st=torch.tensor(U[:,1])
        s.first=torch.tensor(first);s.loc=torch.tensor(tid*721+co);s.loc2=torch.tensor(tid*722+co);s.mask=torch.zeros(T*721).index_fill_(0,s.loc,1.).view(T,721);s.nf=torch.tensor([np.where(tid==i)[0][0] for i in range(T)])
        s.T=T;print('束の数',k)
    def weights(s):
        w=1
        for a in ('sign','syn_count','syn_strength'):
            q=s.net.edge_params[a];w=w*q.semantic_values[q.readers['edges'][s.first]]
        return w
    def __call__(s,stim,dt,state=None,as_states=False):
        n=s.net;B,F,_=stim.shape;par=lambda a:n.node_params[a].semantic_values[n.node_params[a].readers['nodes'][s.nf]]
        b,tc,w=par('bias'),par('time_const'),s.weights();a=dt/torch.clamp(tc,min=dt)
        put=lambda z:torch.zeros(z.shape[0],s.T*721,dtype=z.dtype).index_copy(1,s.loc,z).view(-1,s.T,721)
        x=put(state.nodes.activity.expand(B,-1));out=[];pad=torch.zeros(B,s.T,1);b=b[None,:,None];a=a[None,:,None]
        X=torch.zeros(B*F,s.T*721).index_copy_(1,s.loc,stim.reshape(B*F,-1)).view(B,F,s.T,721)
        for t in range(F):
            x=(x+a*(-x+b+Syn.apply(torch.cat([torch.relu(x),pad],2),w,s.m)+X[:,t]))*s.mask;out.append(x)
        return torch.stack(out,1).reshape(B,F,-1)[:,:,s.loc]
