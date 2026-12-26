import sys,time;sys.path.insert(0,'analysis/same')
from fv import *
from scipy.ndimage import gaussian_filter
torch.set_num_threads(2);part=int(sys.argv[1])
rng=np.random.default_rng(20261226);Cs=[16,48,80,128,175,207,239]
def tex(s):
    z=gaussian_filter(rng.normal(size=(600,600)),s,mode='wrap');z=(z-z.mean())/z.std();return 1/(1+np.exp(-2*z))
names=['gray'];stat=[np.full((382,382),.5)]
for C in Cs:
    for l in ([0,C,255],[255,C,0]): stat.append(ring(l,24));names.append(f'ring{C}{"o" if l[0]==0 else "m"}')
T=[tex([8,14,24][k%3]) for k in range(12)];stat+=[t[:382,:382] for t in T];names+=[f'still{k}' for k in range(12)]
S=render(stat).expand(-1,12,-1,-1)
F=40;mv=[]
for k,t in enumerate(T):
    a=2*np.pi*k/12;d=4.0     # 1コマ4画素 = 受け手の間隔の約1/3
    mv.append(render([np.roll(t,(round(np.sin(a)*d*f),round(np.cos(a)*d*f)),(0,1))[:382,:382] for f in range(F)])[:,0,0])
V=torch.stack(mv)[:,:,None];names+=[f'move{k}' for k in range(12)]
net=None
for i in range(part,50,4):
    t0=time.time();nv=NetworkView(f'flow/0000/{i:03d}');net=nv.init_network(network=net) if net is not None else nv.init_network();dec=nv.init_decoder()['flow'];net.eval();dec.eval()
    fl=[];ac=[]
    for X,cut in ((S,6),(V,10)):
        for b in range(0,len(X),7):
            a,f=run(net,dec,X[b:b+7]);fl.append(f[:,cut:].mean(1).numpy());ac.append(a[:,cut:].mean(1).numpy())
            if i==0 and cut==6 and b==0: print('止まった図の揺れ',float((f[:,6]-f[:,-1]).abs().max()),float(f[:,-1].abs().max()),flush=True)
    np.savez(f'data/analysis/same1/n{i:03d}.npz',flow=np.concatenate(fl).astype('f4'),act=np.concatenate(ac).astype('f2'),names=names);print(i,round(time.time()-t0,1),flush=True)
