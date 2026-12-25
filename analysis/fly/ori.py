import pandas as pd,numpy as np,pyarrow.feather as f
D='/home/deephp/Claude/Perception-Conjectures/data/literature/fly/'
a=pd.read_feather(D+'ann.feather',columns=['bodyId','type','instance','assignedOlHex1','assignedOlHex2']).dropna(subset=['type'])
a['side']=a.instance.astype(str).str.extract(r'_([LR])$')[0]
T=a[a.type.str.match(r'^(T4|T5)[abcd]$')|a.type.isin(['L4','C3','C2','L2','Tm2','Tm1','T1','L5','Am','Lai'])]
m=a.set_index('bodyId');m=m[~m.index.duplicated()]
t=f.read_table(D+'w.feather',columns=['body_pre','body_post','weight'],memory_map=True).to_pandas()
def ann(d):
    for s in('pre','post'):
        q=m.reindex(d['body_'+s]);d['t_'+s]=q.type.values;d['s_'+s]=q.side.values;d['x_'+s]=((q.assignedOlHex1-q.assignedOlHex2)/2).astype(float).values;d['y_'+s]=((q.assignedOlHex1+q.assignedOlHex2)/2).astype(float).values
    return d
S=set(T.bodyId);t=ann(t[t.body_post.isin(S)|t.body_pre.isin(S)].copy())
def cen(d,key,s):
    w=d.weight;return pd.DataFrame({'x':(d['x_'+s]*w).groupby(d[key]).sum()/w.groupby(d[key]).sum(),'y':(d['y_'+s]*w).groupby(d[key]).sum()/w.groupby(d[key]).sum()})
print('x=(h1-h2)/2 , y=(h1+h2)/2')
for sub,(p,q) in {**{'T4'+k:('Mi9','Mi4') for k in 'abcd'},**{'T5'+k:('Tm9','Tm2') for k in 'abcd'}}.items():
  for s in 'LR':
    g=t[(t.t_post==sub)&(t.s_post==s)];A=cen(g[(g.t_pre==p)&g.x_pre.notna()],'body_post','pre');B=cen(g[(g.t_pre==q)&g.x_pre.notna()],'body_post','pre');d=(A-B).dropna()
    print(sub,s,f'{p}-{q}',len(d),d.mean().round(2).tolist(),'x>0の割合',round((d.x>0).mean(),2),'y>0',round((d.y>0).mean(),2))
for s in 'LR':
  for p in('Tm2','Tm1','Tm4','L4'):
    for q in('C3',):
      g=t[(t.t_pre==p)&(t.t_post==q)&(t.s_post==s)];print(p,q,s,'syn',int(g.weight.sum()),'dx,dy',[round(np.average((g[c+'_pre']-g[c+'_post'])[g.x_pre.notna()&g.x_post.notna()],weights=g.weight[g.x_pre.notna()&g.x_post.notna()]),2) if p!='L4' else None for c in 'xy'])
  # L4 の番地 = L2->L4 の重い柱
  g=t[(t.t_pre=='L2')&(t.t_post=='L4')&(t.s_post==s)&t.x_pre.notna()];b=g.sort_values('weight').groupby('body_post').tail(1).set_index('body_post')
  g=t[(t.t_pre=='Tm2')&False]
  for q in('Tm2','L2','C3'):
    g=t[(t.t_pre=='L4')&(t.t_post==q)&(t.s_post==s)&t.x_post.notna()].copy();g['x']=g.body_pre.map(b.x_pre);g['y']=g.body_pre.map(b.y_pre);g=g[g.x.notna()&((g.x-g.x_post).abs()<4)]
    if len(g): print('L4(番地はL2から)->',q,s,len(g),round(np.average(g.x-g.x_post,weights=g.weight),2),round(np.average(g.y-g.y_post,weights=g.weight),2))
  c=t[(t.t_post=='C3')&(t.s_post==s)];n=c.body_post.nunique();r=(c.groupby('t_pre').weight.sum()/n).sort_values(ascending=False);print(s,'C3 への入力/個 合計(型あり)',round(c[c.t_pre.notna()].weight.sum()/n,1),r.head(14).round(1).to_dict(),'Tm1',round(r.get('Tm1',0),2))
  c=t[(t.t_pre=='C3')&(t.s_pre==s)];n=c.body_pre.nunique();r=(c.groupby('t_post').weight.sum()/n).sort_values(ascending=False);print(s,'C3 から',r.head(12).round(1).to_dict())
  for q in ['T4a','T4b','T4c','T4d']:
    g=t[(t.t_pre=='C3')&(t.t_post==q)&(t.s_post==s)];print(q,round(g.weight.sum()/a[(a.type==q)&(a.side==s)].shape[0],2),end=' ')
    g=t[(t.t_pre==q)&(t.t_post=='C3')&(t.s_post==s)];print('->C3',round(g.weight.sum()/n,2),end=' | ')
  print()
