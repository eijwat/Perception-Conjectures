import numpy as np
Z=np.load('data/analysis/silence/stim.npz');L=[str(x) for x in Z['label']];k=[i for i,l in enumerate(L) if l.split('|')[0] in ('foot','mf','disk','speed2','speed4')];D=np.load('data/analysis/func/stim.npz');nm=list(D['names']);x=D['X'][nm.index('con0.2')];x=np.concatenate([x,np.repeat(x[:,-1:],18,1)],1)
np.savez('data/analysis/silence/stim2.npz',X=np.concatenate([Z['X'][k],x]).astype('f4'),label=[L[i] for i in k]+[f'con0.2|{j*60+10}|0' for j in range(6)]);print(len(k)+6)
