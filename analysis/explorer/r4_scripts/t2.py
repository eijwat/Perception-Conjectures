import numpy as np
D='/home/deephp/Claude/Perception-Conjectures/data/gaze/things/'
z=np.load(D+'view.npz'); X,s=z['X'],z['s']; I=X[:,:3].astype(int)-1; c=X[:,3].astype(int)-1; rt=X[:,4]; nc=X[:,5].astype(int); hit=X[:,6].astype(int); tr=X[:,7].astype(int)
print('種類',np.bincount(nc)); N=len(c)
# 1 人ごとの位置の偏りと, 直前と同じ位置を答える率
n=np.bincount(s); P=np.stack([np.bincount(s,c==k) for k in range(3)],1)/n[:,None]; big=n>=400
print('400試行以上の人',big.sum(),'最多位置の割合の分布',np.percentile(P[big].max(1),[0,10,50,90,99,100]).round(3))
for L in range(1,20):
    k=(hit[L:]==hit[:-L])&(s[L:]==s[:-L])&(tr[L:]-tr[:-L]==L); same=(c[L:]==c[:-L])[k]
    ps=(P[s[L:][k]]**2).sum(1).mean()
    if L in(1,2,3,4,5,8,12,19): print('遅れ',L,'組',k.sum(),'同じ位置',round(100*same.mean(),2),'偏りからの予想',round(100*ps,2))
# 2 物ごとの「仲間はずれ」率
o=I[np.arange(N),c]; app=np.bincount(I.ravel(),minlength=1854); od=np.bincount(o,minlength=1854); p=od/app
w=[l.split('\t')[0] for l in open(D+'items1854names.tsv',encoding='utf-8')][1:1855]; q=np.argsort(p); print('物の率 分位',np.percentile(p,[0,5,25,50,75,95,100]).round(3)); print('低い',[(w[i],round(p[i],2)) for i in q[:12]]); print('高い',[(w[i],round(p[i],2)) for i in q[-12:]])
# 3 位置ごとに物の率が変わるか
zz=[]
for k in range(3):
    a=np.bincount(I[:,k],minlength=1854); b=np.bincount(I[:,k],c==k,minlength=1854); base=(c==k).mean()/(1/3); e=p*base; zz.append((b/a-e)/np.sqrt(e*(1-e)/a))
zz=np.array(zz); print('位置×物 z の標準偏差(偶然なら約0.8)',zz.std(1).round(2),'最大',np.abs(zz).max().round(1))
# 4 trial_nr
print('番目ごとの位置',[[round(float((c[tr==t]==k).mean()),3) for k in range(3)] for t in(1,2,5,10,15,19,20)]); print('番目ごとの時間中央',[int(np.median(rt[tr==t])) for t in range(1,21)])
# 5 同じ組を同じ人がくり返す
key=np.sort(I,1); kk=key[:,0]*1854*1854+key[:,1]*1854+key[:,2]; od2=np.lexsort((np.arange(N),kk,s)); a,b=od2[:-1],od2[1:]; m=(kk[a]==kk[b])&(s[a]==s[b]); a,b=a[m],b[m]; sm=o[a]==o[b]
print('同じ人のくり返し',m.sum(),'一致',sm.mean().round(3),'同じHIT',(hit[a]==hit[b]).mean().round(3),'並びも同じ',(I[a]==I[b]).all(1).mean().round(3))
u,cn=np.unique(kk[a],return_counts=True); print('くり返された組',len(u),'回数',np.percentile(cn,[0,50,100]))
