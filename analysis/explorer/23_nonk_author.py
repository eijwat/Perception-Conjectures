"""「非北岡」に北岡作品の転載がどれだけ混じるか(作者・題・クレジット欄に名前があるものだけ。下限)"""
from common import *
m=load_meta(); m=m[(m.grp=='illusion')&(m.K==0)]; r=pd.read_csv(IDX+'records.csv',low_memory=False); r=r[r.picture.isin(m.picture)]
t=r[['title','author','credit','page_url','file_url']].fillna('').agg(' '.join,axis=1).str.contains('kitaoka|akiyoshi|北岡|ritsumei',case=False); s=set(r.picture[t]); m['nk']=m.picture.isin(s)
print(m.groupby('fam').nk.agg(['sum','count']).T.to_string()); print(m.nk.mean()); m[m.nk][['picture']].to_csv(OUT+'nonk_named_kitaoka.csv',index=False)
