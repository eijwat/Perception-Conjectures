"""眺める分/確かめる分を、中身を読む前に固定する。単位: 北岡=ページ名の語幹(数字を除く), ほか=(出典,作者) , 作者名のない出典=ページ。
同じ絵(picture)や同じ作品(works.work)が両方に入る時は、つながった全体を眺める分へ。DBは読むだけ。"""
import sqlite3,hashlib,re,csv,collections,urllib.parse
c=sqlite3.connect('file:/home/deephp/Claude/illusions/work/illusions.db?mode=ro',uri=True)
R=c.execute("""select i.id,i.source,coalesce(i.author,''),coalesce(i.page_url,''),p.picture,coalesce(w.work,p.picture),length(coalesce(i.description,''))
 from picture_labels p join picture_files f on f.picture=p.picture join items i on i.image_sha256=f.sha256
 left join works w on w.picture=p.picture where p.label='illusion'
 and i.source<>'bach' and i.id not in (select item_id from item_flags where flag='no_ai_input')
 and p.picture not in (select f2.picture from picture_files f2 join items j on j.image_sha256=f2.sha256 join item_flags g on g.item_id=j.id where g.flag='no_ai_input')""").fetchall()
def unit(s,a,u):
    stem=re.sub(r'\d+','',urllib.parse.unquote(u).split('/')[-1].split('.')[0].lower()).strip('-_')
    if s=='kitaoka': return 'kitaoka:'+re.sub(r'(e|j)$','',stem)
    if a and s not in('ntt','sugihara','arai','anstis'): return 'author:'+a.split(',')[0].strip().lower()
    if s in('anstis','arai','sugihara','ntt','novick'): return 'author:'+s
    return s+':'+urllib.parse.unquote(u).split('?')[0].rstrip('/').split('/')[-1].lower()
half=lambda x:int(hashlib.sha256(('gaze1|'+x).encode()).hexdigest(),16)%2
rows=[(r,unit(r[1],r[2],r[3])) for r in R]
look={u for _,u in rows if half(u)==0}
fix={'author:anstis':0,'author:arai':1,'author:novick':1,'author:david novick':1,'author:ntt':0,'author:sugihara':1}   # 説明のある作者が両側に入るように、中身を見る前に指定
side={u:fix.get(u,half(u)) for _,u in rows}
W=collections.defaultdict(set)
for r,u in rows: W[r[5]].add(side[u])
with open('data/analysis/gaze1/split.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow('item picture work source unit side'.split()); T=collections.defaultdict(lambda:[0,0,0])
    for r,u in rows:
        s='look' if 0 in W[r[5]] else 'confirm'
        w.writerow([r[0],r[4],r[5],r[1],u,s]); t=T[(r[1],s)]; t[0]+=1; t[1]+=r[6]>40; t[2]+=r[6]
for k,v in sorted(T.items()): print(*k,*v)
print('units',{s:len({u for u in side if side[u]==s}) for s in(0,1)})
print('kitaoka look stems',sorted(u[8:] for u in side if u.startswith('kitaoka') and side[u]==0))
