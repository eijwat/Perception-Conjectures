import numpy as np
D='/home/deephp/Claude/Perception-Conjectures/data/gaze/things/'
z=np.load(D+'view.npz'); X,s=z['X'],z['s']; I=X[:,:3].astype(int)-1; c=X[:,3].astype(int)-1; N=len(c); o=I[np.arange(N),c]; p=np.load('/tmp/claude-1000/s/935508698358/scratchpad/explorer/t3_p.npy')
w=[l.split('\t')[0] for l in open(D+'items1854names.tsv',encoding='utf-8')][1:1855]
srt=np.argsort(I,1); key=np.take_along_axis(I,srt,1); ps=np.take_along_axis(p,srt,1); r=(key==o[:,None]).argmax(1); kk=key[:,0]*1854*1854+key[:,1]*1854+key[:,2]
od=np.lexsort((np.arange(N),s,kk)); f=np.r_[True,(kk[od][1:]!=kk[od][:-1])|(s[od][1:]!=s[od][:-1])]; q=od[f]
u,g,ct=np.unique(kk[q],return_inverse=True,return_counts=True); M=np.zeros((len(u),3)); np.add.at(M,(g,r[q]),1); first=np.full(len(u),-1); first[g]=q
k=ct>=12; print('12人以上が見た組',k.sum(),'人数の中央',np.median(ct[k])); F=M[k]/M[k].sum(1,keepdims=True); Q=ps[first[k]]; m=np.sort(F,1)
print('最多の割合',np.percentile(m[:,2],[5,25,50,75,95]).round(2),'予測の最多と一致',(F.argmax(1)==Q.argmax(1)).mean().round(3)); d=F.max(1)-Q[np.arange(len(F)),F.argmax(1)]
for i in np.argsort(-d)[:15]: print([w[j] for j in key[first[k][i]]],'人の割合',F[i].round(2),'予測',Q[i].round(2),int(ct[k][i]))
