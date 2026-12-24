import sys; S='/tmp/claude-1000/s/935508698358/scratchpad/explorer/'; sys.path.insert(0,S); from ras import *; import csv; from scipy.io import loadmat
from rd import rd
D='data/gaze/ori/'
L=[]
for e in('01','02'):
    a=rd(D+f'5158542_SD_RM_Exp{e}_dataset.csv'); 
    for o in np.unique(a['obs'])[:10]: k=a['obs']==o; L.append((f'RM{e} obs{o:.0f} n{k.sum()}',a['theta'][k],a['error'][k],(0,180),(-90,90)))
panels(L,S+'p1.png')
m=loadmat(D+'4632855_Experiment_01_dataset.mat',squeeze_me=True); print([k for k in m if k[0]!='_'],type(m[[k for k in m if k[0]!='_'][0]]),getattr(m[[k for k in m if k[0]!='_'][0]],'dtype',None))
