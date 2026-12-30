"""重ね縞の部品の縞を1つずつ(もとの図と同じ濃さ)。label: comp|縞の番号|a|s"""
import sys;sys.path.insert(0,'analysis/pairs')
from stim import *
J=[]
for a in (0,90,180,270):
    for s in (1,-1):
        for i,d in enumerate((20,55)):
            t=np.radians(a+s*d);v=4*np.cos(np.radians(d));J.append((f'comp|{i}|{a}|{s}',(lambda t,v:lambda f:sm(.5+.25*np.sin(2*np.pi*(X*np.cos(t)+Y*np.sin(t)-v*f)/52)))(t,v)))
torch.set_num_threads(1)
with ThreadPoolExecutor(6) as ex: R=np.stack(list(ex.map(lambda j:EYE(torch.tensor(np.stack([j[1](f) for f in range(T)]),dtype=torch.float32)[:,None]).reshape(T,-1).numpy(),J))).astype('f4')
np.savez('data/analysis/pairs/stim3.npz',X=R,label=[j[0] for j in J]);print(R.shape)
