"""12の錯視のすべての組を三組で(探り)。同じ数で割った組は印*。"""
import sys;sys.path.insert(0,'analysis/pairs')
from measure import *;from scipy.stats import spearmanr
G=[[f'p{i:02d}' for i in range(50)],[f'n{i:02d}' for i in list(range(4,24))+list(range(44,64))],[f'n{i:02d}' for i in list(range(24,40))+list(range(64,88))]]
o=[M(g) for g in G];n=o[0][0];C=np.stack([spearmanr(x[1])[0] for x in o]);sh={'薄いと遅い','暗いと遅い','逆ファイ'};L=[]
for i in range(len(n)):
    for j in range(i): c_=C[:,i,j];L.append((abs(c_).min() if abs(np.sign(c_).sum())==3 else 0,n[i]+' × '+n[j]+('*' if n[i] in sh and n[j] in sh else ''),c_.round(2)))
for a,b,c_ in sorted(L,reverse=True,key=lambda t:t[0])[:24]: print(b,*c_)
print('網による散らばり(四分位の幅 / 中央)');[print('  ',k,(np.subtract(*np.quantile(np.concatenate([x[1][:,j] for x in o]),[.75,.25]))/abs(np.median(np.concatenate([x[1][:,j] for x in o])))).round(2)) for j,k in enumerate(n)]
