"""一人称映像の計算の見積もり用: 作った絵で光流の1枚あたりの時間を測る(映像は使わない)"""
import os; os.environ['OPENBLAS_NUM_THREADS']='1'; os.environ['OMP_NUM_THREADS']='1'
import time,numpy as np; from scipy.ndimage import gaussian_filter as G, shift; from skimage.registration import optical_flow_ilk,optical_flow_tvl1
g=np.random.RandomState(0)
for h,w in((192,256),(384,512)):
    a=G(g.normal(size=(h,w)),2); a=(a-a.min())/np.ptp(a); b=shift(a,(1.5,-2),order=1,mode='nearest')
    for nm,f in(('ILK',lambda:optical_flow_ilk(a,b,radius=7)),('TV-L1',lambda:optical_flow_tvl1(a,b))):
        t=time.time(); v,u=f(); t=time.time()-t; m=(slice(20,-20),)*2; print(w,'x',h,nm,round(t,2),'秒/組 誤差(px)',round(float(np.hypot(v[m]-1.5,u[m]+2).mean()),2))
