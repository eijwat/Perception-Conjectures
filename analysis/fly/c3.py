import pandas as pd,numpy as np
t=pd.read_pickle('hexpairs.pkl')
def ker(p,q,s):
    g=t[(t.t_pre==p)&(t.t_post==q)&(t.s_pre==s)];n=g.body_post.nunique()
    x=((g.du-g.dv)).round().astype(int);y=(g.du+g.dv).round().astype(int)
    return g,n,x,y
for p,q in [('Tm2','C3'),('Tm1','C3'),('Tm4','C3'),('Tm9','C3'),('L2','C3'),('Tm2','C2'),('Tm1','C2'),('Tm20','C3')]:
    for s in 'LR':
        g,n,x,y=ker(p,q,s)
        if n<100: print(p,q,s,'n',n);continue
        k=g.assign(du=g.du.round(),dv=g.dv.round()).groupby(['du','dv']).weight.sum()/n;top=k.sort_values(ascending=False).head(6)
        far=((g.du.abs()<=6)&(g.dv.abs()<=6));w=g.weight
        c=g[far].assign(z=w*(g.du-g.dv)/2).groupby('body_post')[['z','weight']].sum();c=c.z/c.weight
        print(p,'->',q,s,'受け手',n,'1個あたり',round(w.sum()/n,1),{(int(a),int(b)):round(v,2) for (a,b),v in top.items()},'同じ柱',round(k.get((0,0),0),2),'横ずれ>0の受け手',round((c>0.2).mean(),2),'<0',round((c<-.2).mean(),2))
# 場所による違い(前後・上下)
for s in 'LR':
    g=t[(t.t_pre=='Tm2')&(t.t_post=='C3')&(t.s_pre==s)&(t.du.abs()<=6)&(t.dv.abs()<=6)].copy()
    for nm,z in (('横の場所 u-v',g.u_post-g.v_post),('縦の場所 u+v',g.u_post+g.v_post)):
        b=pd.qcut(z,5,labels=False);print(s,nm,[round(np.average((h.du-h.dv)/2,weights=h.weight),2) for _,h in g.groupby(b)],'縦ずれ',[round(np.average((h.du+h.dv)/2,weights=h.weight),2) for _,h in g.groupby(b)])
n=pd.read_feather('nt09.feather');print(n[n.cell_type.isin(['Tm1','Tm2','C3','C2','L2'])].groupby('cell_type').consensus_nt.agg(lambda s:s.value_counts().index[0]).to_dict())
