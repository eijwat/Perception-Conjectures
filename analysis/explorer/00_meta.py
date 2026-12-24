from common import *
import sqlite3
p=pd.read_csv(IDX+'pictures.csv',low_memory=False)
r=pd.read_csv(IDX+'records.csv',low_memory=False)
p=p[(p.no_ai_input!=1)&(p.small==0)&(p.work_rep==1)&(p.demo==0)]
p['K']=p.sources.str.contains('kitaoka').astype(int)
il=p[(p.in_classification==1)].assign(grp='illusion')
rng=np.random.RandomState(0)
def samp(d,n): return d.iloc[rng.permutation(len(d))[:n]]
ni=p[p.label=='not_illusion']; tr=p[p.label=='trick']
c=pd.concat([il]+[samp(ni[ni.K==k],2000).assign(grp='not') for k in(0,1)]+[samp(tr[tr.K==0],1500).assign(grp='trick'),tr[tr.K==1].assign(grp='trick')])
r['fp']=r.page_url.fillna('')
g=r.sort_values(['picture','source']).groupby('picture')
c=c.set_index('picture')
c['page']=g.fp.first().reindex(c.index)
c['title']=g.title.first().reindex(c.index).fillna(c.title)
def yr(s):
    for x in s.dropna().astype(str):
        m=re.search(r'(18|19|20)\d\d',x)
        if m: return int(m.group())
    return np.nan
c['year']=r[r.picture.isin(c.index)].groupby('picture').date.agg(yr).reindex(c.index)
c=c.reset_index()
db=sqlite3.connect('file:/home/deephp/Claude/illusions/work/illusions.db?mode=ro',uri=True)
im=pd.read_sql('select sha256,rel_path,disk,bytes from images',db).set_index('sha256')
c['rel_path']=im.rel_path.reindex(c.rep_sha256).values;c['disk']=im.disk.reindex(c.rep_sha256).values;c['bytes']=im.bytes.reindex(c.rep_sha256).values
c['name']=c.illusion_name.map(norm); c['fam']=c.illusion_name.map(family)
# ページ単位で発見用(0)/確認用(1)に分ける: 同じページの連作が両側に入らないように。commons/flickr は1ページ1枚
c['half']=c.page.map(lambda s:h(str(s))%2)
c=c.sample(frac=1,random_state=0).reset_index(drop=True)
c.to_csv(OUT+'meta.csv',index=False)
print(len(c),c.disk.value_counts());print(pd.crosstab(c.fam,[c.grp,c.K]).to_string());print(c.half.mean(), c[c.fam=='other'].name.value_counts().head(60).to_string())
