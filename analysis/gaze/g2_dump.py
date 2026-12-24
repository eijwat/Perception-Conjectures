"""眺める分だけの説明文を、重なりを除いて出典ごとに書き出す(data/analysis/gaze1、リポジトリーの外)。"""
import sqlite3,csv,re,collections
c=sqlite3.connect('file:/home/deephp/Claude/illusions/work/illusions.db?mode=ro',uri=True)
L=[r for r in csv.DictReader(open('data/analysis/gaze1/split.csv')) if r['side']=='look']
seen=set(); out=collections.defaultdict(list)
q={r[0]:r[1:] for r in c.execute('select id,page_url,title,description,author from items')}
for r in sorted(L,key=lambda r:(r['source'],q[int(r['item'])][0] or '',int(r['item']))):
    u,t,d,a=q[int(r['item'])]; d=re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',d or '')).strip(); t=(t or '').strip()
    k=re.sub(r'\W+','',(t+d).lower())
    if len(d)<15 and len(t)<15 or k in seen: continue
    seen.add(k); out[r['source']].append(f"[{r['item']}] <{(u or '').split('/')[-1][:28]}> {t if t not in d else ''} || {d if d!=t else ''}")
for s,v in out.items():
    open(f'data/analysis/gaze1/{s}.txt','w').write('\n'.join(v)); print(s,len(v),sum(map(len,v)))
