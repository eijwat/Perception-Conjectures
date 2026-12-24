import sys; S='/tmp/claude-1000/s/935508698358/scratchpad/explorer/'; sys.path.insert(0,S); from ras import *; from rd import rd; from v3g import groups
P='data/gaze/confdb/data_'; w=lambda d:(d+90)%180-90; L=[]; H=np.zeros((2,18,18),int)
for q,n in enumerate(('Samaha_2017_exp1','Samaha_2017_exp2')):
    a=rd(P+n+'.csv'); x=(a['Stimulus']+90)%180-90; e=w(a['Response']-a['Stimulus']); L.append((n+' pooled: stim centred 0 (-90..90)',x,e,(-90,90),(-90,90)))
    H[q]=np.histogram2d(e,x,[np.arange(-90,91,10)]*2)[0]
a=rd('data/gaze/ori/12699374_SD and SZ-dataset-zenodo.csv'); x=(a['theta']+90)%180-90; e=w(a['resp']-a['theta']); L.append(('SZ pooled',x,e,(-90,90),(-90,90)))
panels(L,S+'p6.png',cols=3,w=480,h=480,r=1)
for q in(0,1): print(H[q][::-1]); 
a=rd(P+'Samaha_2017_exp1.csv'); print(a.keys(),np.unique(a['Response'])[:20],np.nanmin(a['Response']),np.nanmax(a['Response']),np.unique(a['Condition']),np.unique(a['Task']))
