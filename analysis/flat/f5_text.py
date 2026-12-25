"""FLAT5: 錯視の「図 → 見え」の記述を、作者のかたよりを抑えて集め、番号だけで並べる(読むだけ)。"""
import sqlite3,re,csv,random,html,collections
c=sqlite3.connect('file:/home/deephp/Claude/illusions/work/illusions.db?mode=ro',uri=True)
q="""select p.picture,i.title,i.description,i.author,i.source from pictures p join picture_files f on f.picture=p.picture
join items i on i.image_sha256=f.sha256 join picture_labels l on l.picture=p.picture where l.label like '%illusion%' and i.description is not null"""
labels=c.execute("select label,count(*) from picture_labels group by 1 order by 2 desc limit 12").fetchall();print(labels)
per=re.compile(r'appear|seem|look[s ]|perceiv|perceptual|illusor|見え|感じ|apparent',re.I)
flag={r[0] for r in c.execute("select item_id from item_flags where flag='no_ai_input'")}
bad={r[0] for r in c.execute("select distinct f.picture from item_flags g join items i on i.id=g.item_id join picture_files f on f.sha256=i.image_sha256 where g.flag='no_ai_input'")}
best={}
for p,t,d,a,s in c.execute(q):
    if p in bad: continue  # AI に入れない約束の作品
    d=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',d))).strip()
    if per.search(d) and 60<len(d) and len(d)>len(best.get(p,('','','',''))[1]): best[p]=(t or '',d,a or '',s)
seen=set();U=[]
for p,(t,d,a,s) in sorted(best.items()):
    k=d[:80].lower()
    if k in seen: continue
    seen.add(k);U.append((p,t,d,re.sub(r'<[^>]+>','',a)[:60],s))
print('見えの記述つき',len(best),'重なりを除く',len(U),collections.Counter(u[4] for u in U).most_common(8),collections.Counter(u[3] for u in U).most_common(8))
random.seed(5);random.shuffle(U);n=collections.Counter();out=[]
for u in U:
    if n[u[3]]>=12: continue
    n[u[3]]+=1;out.append(u)
print('作者12件まで',len(out))
with open('data/analysis/flat5/key.csv','w') as f:
    w=csv.writer(f);w.writerow(['no','picture','title','author','source']);[w.writerow([i,u[0],u[1],u[3],u[4]]) for i,u in enumerate(out)]
def sent(d):
    S=re.split(r'(?<=[.!?。])\s*',d);k=[x for x in S if per.search(x)];return ' '.join(k)[:330]
with open('data/analysis/flat5/read.txt','w') as f:
    for i,u in enumerate(out): f.write(f'{i:04d} {sent(u[2])}\n')
