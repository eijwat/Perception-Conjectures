import pandas as pd,numpy as np,pyarrow.feather as f
D='/home/deephp/Claude/Perception-Conjectures/data/literature/fly/'
t=pd.read_pickle(D+'hexpairs.pkl');print(t.columns.tolist())
g=t[(t.s_pre=='R')&(t.du.abs()<=6)&(t.dv.abs()<=6)].copy();g['x']=(g.du-g.dv)/2*g.weight;g['y']=(g.du+g.dv)/2*g.weight
q=g.groupby(['t_pre','t_post']).agg(w=('weight','sum'),n=('body_post','nunique'),x=('x','sum'),y=('y','sum'));q.x/=q.w;q.y/=q.w;q['per']=q.w/q.n;q=q[q.n>300];q['a']=np.hypot(q.x*np.sqrt(3),q.y)
print(q.sort_values('a',ascending=False).head(16).round(2).to_string());print(q[q.index.get_level_values(1)=='C3'].round(2).to_string())
for s in 'LR':
  z=t[(t.s_pre==s)&(t.t_pre=='Tm2')&(t.t_post=='C3')];n=z.body_post.nunique();print(s,(z.groupby([z.du.round(),z.dv.round()]).weight.sum()/n).sort_values(ascending=False).head(5).round(2).to_dict())
