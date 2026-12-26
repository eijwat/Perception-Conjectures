import sys,time;sys.path.insert(0,'analysis/same')
from fv import *
torch.set_num_threads(2);i=int(sys.argv[1]);t=time.time();net,dec=load(i);t1=time.time()
S=[[0,48,255],[255,48,0],[0,207,255],[255,207,0]];m=render([ring(s,24) for s in S]).expand(-1,50,-1,-1)
a,f=run(net,dec,m);T=tang(f);c=rc();print(i,'A48',round((T[0]-T[1])/2,4),'A207',round((T[2]-T[3])/2,4),'load',round(t1-t,1),'run',round(time.time()-t1,1),tuple(a.shape),tuple(f.shape),'中心の幅',c.min(0),c.max(0))
