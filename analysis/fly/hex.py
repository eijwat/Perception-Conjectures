"""柱(六角の番地)をもつ型どうしの、つながりの場所のかたより。左右の目で別々に。"""
import pandas as pd,numpy as np,pyarrow.feather as f
a=pd.read_feather('ann.feather',columns=['bodyId','type','somaSide','instance','superclass','assignedOlHex1','assignedOlHex2']).dropna(subset=['assignedOlHex1','type'])
a['side']=a.instance.astype(str).str[-1].where(lambda s:s.isin(['L','R']),a.somaSide.astype(str).str[-2:-1])
a['side']=a.instance.astype(str).str.extract(r'_([LR])$')[0]
print(len(a),a.side.value_counts(dropna=False).to_dict(),a.type.nunique());print(a.groupby('type').size().sort_values(ascending=False).head(70).to_dict())
print(a.groupby('side')[['assignedOlHex1','assignedOlHex2']].describe().T.to_string())
t=f.read_table('w.feather',columns=['body_pre','body_post','weight'],memory_map=True).to_pandas()
m=a.set_index('bodyId');t=t[t.body_pre.isin(m.index)&t.body_post.isin(m.index)]
for s in ('pre','post'):
    q=m.loc[t['body_'+s]]
    t['t_'+s]=q.type.values;t['s_'+s]=q.side.values;t['u_'+s]=q.assignedOlHex1.astype(float).values;t['v_'+s]=q.assignedOlHex2.astype(float).values
t=t[t.s_pre==t.s_post];t['du']=t.u_pre-t.u_post;t['dv']=t.v_pre-t.v_post;t.to_pickle('hexpairs.pkl')
t=t[(t.du.abs()<=6)&(t.dv.abs()<=6)]
for c in ('du','dv'): t['w'+c]=t.weight*t[c]
g=t.groupby(['t_pre','t_post','s_pre']).agg(w=('weight','sum'),n=('body_post','nunique'),du=('wdu','sum'),dv=('wdv','sum'));g['du']/=g.w;g['dv']/=g.w
g=g[g.n>300].unstack('s_pre').dropna();g.columns=[x+'_'+y for x,y in g.columns]
print('両目にある組',len(g),'左右の相関 du,dv',g.du_L.corr(g.du_R).round(3),g.dv_L.corr(g.dv_R).round(3))
g['mu']=(g.du_L+g.du_R)/2;g['mv']=(g.dv_L+g.dv_R)/2;g['x']=np.sqrt(3)/2*(g.mu-g.mv);g['y']=(g.mu+g.mv)/2;g['amp']=np.hypot(g.x,g.y)
g['w_per']=(g.w_L+g.w_R)/(g.n_L+g.n_R);g.to_pickle('hexmean.pkl')
print(g[g.w_per>2].sort_values('amp',ascending=False)[['w_per','du_L','du_R','dv_L','dv_R','x','y','amp']].head(60).round(2).to_string());print(g.amp.describe().round(3).to_dict())
