"""GAZE2: 眺める分から、説明の語で部品の候補を集め、一覧の絵と原文の抜き出しにする。引数: 名前 正規表現 上限 [north=北岡も]"""
import sqlite3,csv,re,sys,random,os
from PIL import Image,ImageDraw,ImageFont
O='data/analysis/gaze2/'; c=sqlite3.connect('file:/home/deephp/Claude/illusions/work/illusions.db?mode=ro',uri=True)
nm,rx,mx=sys.argv[1],re.compile(sys.argv[2],re.I),int(sys.argv[3]); kit=len(sys.argv)>4
R=[r for r in csv.DictReader(open('data/analysis/gaze1/split.csv')) if r['side']=='look']; random.Random(1).shuffle(R); seen=set(); H=[]; U={}
for r in R:
    if r['work'] in seen or (r['source']=='kitaoka')!=kit: continue
    q=c.execute("select i.title,i.description,m.disk,m.rel_path,m.frames from items i join images m on m.sha256=i.image_sha256 where i.id=?",(r['item'],)).fetchone()
    if not q: continue
    s=(q[0] or '')+' | '+re.sub(r'\s+',' ',q[1] or ''); m=rx.search(s)
    if m and U.get(r['unit'],0)<(12 if kit else 6): seen.add(r['work']); U[r['unit']]=U.get(r['unit'],0)+1; H.append((r,s,m.start(),q))
print(nm,'件',len(H)); H=H[:mx]; H.sort(key=lambda h:int(h[0]['item'])); F=ImageFont.load_default(12); W=214
for b in range(0,len(H),28):
    S=Image.new('RGB',(7*W,4*(W+15)),'white'); d=ImageDraw.Draw(S)
    for j,(r,s,p,q) in enumerate(H[b:b+28]):
        X,Y=j%7*W,j//7*(W+15); d.text((X+2,Y),r['item']+' '+r['source'][:7]+(' mov' if (q[4] or 1)>1 else ''),fill='red',font=F)
        try:
            im=Image.open(f'/run/media/deephp/{q[2]}/illusions/{q[3]}' if os.path.exists(f'/run/media/deephp/{q[2]}/illusions/{q[3]}') else f'/run/media/deephp/{q[2]}/{q[3]}'); im=im.convert('RGB'); im.thumbnail((W-6,W-4),Image.LANCZOS); S.paste(im,(X+3,Y+14))
        except Exception as e: d.text((X+4,Y+50),'ERR',fill='red',font=F)
    S.save(O+f'm_{nm}_{b//28}.png')
for r,s,p,q in H: print('##',r['item'],r['source'],s[:60],'…',s[max(0,p-120):p+260])
