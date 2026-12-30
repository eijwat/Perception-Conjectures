import numpy as np
A=np.stack(np.meshgrid(*[np.arange(4)]*6,indexing='ij'),-1).reshape(-1,6);w=4**np.arange(6);c=np.min([np.roll(A,k,1)@w for k in range(6)],0);rep=np.unique(c);R=np.stack([(rep//4**k)%4 for k in range(6)],1);can=lambda X:np.min([np.roll(X,k,1)@w for k in range(6)],0);mir=np.searchsorted(rep,can(R[:,::-1]));inv=np.searchsorted(rep,can(3-R))
np.savez('data/analysis/seq/seq.npz',R=R,mir=mir,inv=inv);print(len(rep),'左右が別',(mir!=np.arange(len(rep))).sum())
