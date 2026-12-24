"""要約統計の結果の点検(結果を見た後に足した。主の判定は変えない)。1 しきい値を連続に変える 2 くり返しを150→450に 3 窓を小さく(24px)"""
import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import sys,importlib,numpy as np; from multiprocessing import Pool; from scipy.signal import find_peaks
P=importlib.import_module('46_r3_ld_pool'); K=P.K; C=P.cases()
def proms(x,i): # 帯の近くの山の突出(原図の最大に対する比、大きい順)
    nm,z,two=C[i]; b=C[i-1][1] if two==-1 else z; t=P.taper(b); f=K.freq(b); r=K.prof(t/t.std(),f); ref=r[1][abs(r[0])<15].max(); X,B=K.prof(x.astype(float),K.freq(z)); k=abs(X)<=15; p,q=find_peaks(np.r_[0,B[k],0],prominence=1e-6,distance=3); s=np.sort(q['prominences'])[::-1]/ref; return np.r_[s,0,0,0][:4]
def job(a): i,D,s,it=a; x,l,_=P.synth(C[i][1],D,s,it); return i,D,it,proms(x,i),l
def table(Q,lab):
    ths=np.arange(.04,.5,.01); ok=[]
    for th in ths:
        r={i:np.mean([(np.array(v)>=th).sum()>=3 for v in Q[i]]) for i in Q}; g=min(r[i] for i in(0,3,6)); b=max(r[i] for i in(2,5)); ok.append((g>=.5 and b<.5, g-b, th))
    best=max(ok,key=lambda a:a[1]); print(lab,'5条件とも合うしきい値:',[round(float(a[2]),2) for a in ok if a[0]] or 'なし','| (位相ずれの最低−明暗反転の最高)の最大',round(float(best[1]),2),'| 3番目の山の中央値',{C[i][0]:round(float(np.median([v[2] for v in Q[i]])),2) for i in Q})
if __name__=='__main__':
    d=np.load(K.D+'ld_synth.npz'); m,x=d['meta'],d['x']; T=[i for i in range(8) if C[i][2]>=0]
    for D in(20,32,50): table({i:[proms(q,i) for q in x[(m[:,0]==i)&(m[:,1]==D)]] for i in T},f'窓{2*D}px')
    J=[(i,32,s,450) for s in range(3) for i in T]+[(i,12,s,150) for s in range(4) for i in T]
    with Pool(4) as p: r=p.map(job,J,chunksize=1)
    for D,it in((32,450),(12,150)):
        Q={i:[a[3] for a in r if a[0]==i and a[1]==D] for i in T}; print('--',2*D,'px くり返し',it,'残りの誤差',[round(float(np.median([a[4] for a in r if a[0]==i and a[1]==D])),5) for i in T]); print('  固定の25%での山の数',{C[i][0]:[int((v>=.25).sum()) for v in Q[i]] for i in T}); table(Q,'  ')
