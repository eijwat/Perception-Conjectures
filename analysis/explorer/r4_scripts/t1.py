import numpy as np
z=np.load('/home/deephp/Claude/Perception-Conjectures/data/gaze/things/view.npz'); X,s=z['X'],z['s']; print(z['cols'])
print(X[:12]); 
for j,c in enumerate(z['cols']): v=X[:,j]; print(c,np.nanpercentile(v,[0,1,25,50,75,99,100]),'欠',int(np.isnan(v).sum()))
n=np.bincount(s); print('人',len(n),np.percentile(n,[0,10,50,90,100])); print('答え',np.unique(X[:,3],return_counts=True)); print('trial_nr',len(np.unique(X[:,7])))
i=np.flatnonzero(s==np.argsort(-n)[3])[:60]; print('ある人の答え',X[i,3].astype(int).tolist(),'時間',X[i,4].astype(int).tolist())
