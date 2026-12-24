import sys; S='/tmp/claude-1000/s/935508698358/scratchpad/explorer/'; sys.path.insert(0,S); import numpy as np; from v8 import load
P='data/gaze/confdb/data_'
for n in('Adler_2018_Expt1','Adler_2018_Expt2','Adler_2018_Expt3','Denison_2018'):
    a,g,_=load(P+n+'.csv'); o=a['Orientation']; r=(a['Response']==2)*1.; T=a.get('Task'); B=np.arange(-20,21,2)
    for task in(np.unique(T) if T is not None else['-']):
        hi=np.isin(a['Difficulty'],np.unique(a['Difficulty'])[:3])&((T==task) if T is not None else True); print(n,task,'横:傾き',B[:-1][::1].tolist())
        for i in g:
            k=i[hi[i]]; 
            if len(k)<100: continue
            print('  ',a['Subj_idx'][i[0]],' '.join(f'{100*r[k][(o[k]>=x)&(o[k]<x+2)].mean():3.0f}' if ((o[k]>=x)&(o[k]<x+2)).sum()>5 else ' --' for x in B[:-1]))
