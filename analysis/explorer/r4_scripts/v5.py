import sys; S='/tmp/claude-1000/s/935508698358/scratchpad/explorer/'; sys.path.insert(0,S); from ras import *; from rd import rd; from v3g import groups
P='data/gaze/confdb/data_'; L=[]
def add(n,x,y,k,xl=None,yl=None):
    a=rd(P+n+'.csv'); a.setdefault('Subj_idx',a[list(a)[0]]); X,Y=(q(a) if callable(q) else a[q] for q in(x,y)); 
    for i in groups(a['Subj_idx'])[:k]: L.append((f"{n} s{a['Subj_idx'][i[0]]}",X[i],Y[i],xl or tuple(np.nanpercentile(X,[0,100])),yl or tuple(np.nanpercentile(Y,[.2,99.8]))))
w=lambda d,p:(d+p/2)%p-p/2
add('Samaha_2017_exp1','Stimulus',lambda a:w(a['Response']-a['Stimulus'],180),5,(0,180),(-90,90))
add('Samaha_2017_exp2','Stimulus',lambda a:w(a['Response']-a['Stimulus'],180),5,(0,180),(-90,90))
add('Kreis_2019','Stimulus',lambda a:w(a['Response']-a['Stimulus'],360) if a['Response'].max()>2 else w(a['Response_angle_in_degrees']-a['Stimulus'],360),5,(0,360),(-180,180))
add('Duyan_unpub_Exp1','Stimulus','Response',5); add('Duyan_unpub_Exp2','Stimulus','Response',5); add('Duyan_2018_Exp1','Stimulus','Response',5); add('Xiang_2021','Stimulus','Response',5)
panels(L,S+'p5.png',cols=5,h=190)
import subprocess
for n in('Kreis_2019','Xiang_2021','Duyan_unpub_Exp1'): print(open(P+n+'.csv').read()[:500])
