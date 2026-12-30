import sys,numpy as np,glob,os;D=sys.argv[1] if len(sys.argv)>1 else "map";sys.path.insert(0,'analysis/designer/AGE02')
from scipy.stats import spearmanr
from human import table
G=[(0,.37),(0,1),(.13,.2),(.13,.37),(.13,.62),(.167,.833),(.26,.37),(.333,.667),(.38,.87),(.63,.74),(.63,.87),(.63,1),(.85,.87)]
t=table(list(range(10,21)));print(np.abs(np.array(list(t.index))-np.array(G)).max());h=t.mean(axis=1).values
q=[os.path.basename(f)[:-4] for f in sorted(glob.glob(f'data/analysis/age02/{D}/*.npy'))];A=np.stack([np.load(f'data/analysis/age02/{D}/{x}.npy') for x in q])
for s in 'pn':
    a=A[[x[0]==s for x in q]]
    if not len(a): continue
    r=np.array([spearmanr(h,v)[0] for v in a]);b=a@h/(h@h);res=np.sqrt(((a-np.outer(b,h))**2).mean(1));print(s,len(a),'人の表との順位相関',np.quantile(r,[0,.1,.25,.5,.75,.9,1]).round(2),'平均の型と人',spearmanr(h,a.mean(0))[0].round(2),'倍率b 中央',np.median(b).round(4),'負の網',(b<0).sum(),'説明できる割合',np.median(1-(res**2)/(a**2).mean(1)).round(2));print(' 平均の型',np.c_[h,a.mean(0)*100].round(2).T)
