import json,glob,numpy as np,pandas as pd
d=pd.DataFrame(sum((json.load(open(f)) for f in glob.glob('out/*.json')),[]))
W=[c for c in d if c[0]=='w']; d['white9']=d[W].mean(axis=1); d['sbc4']=d.s4; d['sbc6']=d.s6; d['chk4']=d.c4;d['chk3']=d.c3;d['w24']=d['w24']
M=['r2','w24','white9','w22','w46','sbc4','sbc6','chk3','chk4']
g=d.groupby(['seed','kind'])[M].mean().unstack(); n=d.seed.nunique(); print('seeds',n)
print(d.groupby('kind')[M].mean().round(3))
for m in M:
    x=g[m]; print(m,{k:'%+.3f±%.3f'%((x[k]-x['none']).mean(),2.1*(x[k]-x['none']).std()/n**.5) for k in x if k!='none'})
x=g['white9']; print('strip-square',(x.strip-x.square).mean(),2.1*(x.strip-x.square).std()/n**.5,'strip-half',(x.strip-x.half).mean(),'strip-wide',(x.strip-x.wide).mean())
print('by hidden'); print(d.groupby(['h','kind'])[['white9','w24','r2']].mean().unstack(0).round(3))
