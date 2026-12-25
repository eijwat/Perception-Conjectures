"""FLAT2: 日常の動画のこま84枚(Ego4D・FPSI)と錯視84枚(北岡さんのページは17枚まで、1回目の絵と重なる絵は除く)を、同じ「ただの絵」として混ぜる。ラベルも説明も伏せ、番号だけの一覧にする。
答えは data/analysis/flat2/key.csv(読み終えるまで開かない)。眺める分だけ。DB と絵は読むだけ。"""
import csv,glob,hashlib,os,random,sqlite3
import av
import numpy as np
from PIL import Image,ImageDraw,ImageFont
O='data/analysis/flat2/'; rng=random.Random(20251226); Image.MAX_IMAGE_PIXELS=None
c=sqlite3.connect('file:/home/deephp/Claude/illusions/work/illusions.db?mode=ro',uri=True)
def path(item):
    q=c.execute("select m.disk,m.rel_path,coalesce(m.frames,1) from items i join images m on m.sha256=i.image_sha256 where i.id=?",(item,)).fetchone()
    if not q or q[0]=='DISK01': return None
    for p in(f'/run/media/deephp/{q[0]}/illusions/{q[1]}',f'/run/media/deephp/{q[0]}/{q[1]}'):
        if os.path.exists(p): return p
def load(p):
    im=Image.open(p); n=getattr(im,'n_frames',1)
    if n>1: im.seek(n//3)
    im=im.convert('RGBA'); b=Image.new('RGBA',im.size,'white'); b.alpha_composite(im); im=b.convert('RGB')
    if min(im.size)<120: raise ValueError('small')
    im.thumbnail((420,360),Image.LANCZOS); return im
sig=lambda im:np.asarray(im.convert('L').resize((16,16)),float)
old={r[2] for r in csv.reader(open('data/analysis/flat1/key.csv'))}; S0=[]
for q in old:
    p=path(q) if q.isdigit() else None
    if p: S0.append(sig(load(p)))
new=lambda im:all(np.abs(sig(im)-t).mean()>6 for t in S0)
P=[]
ill=[(r['item'],r['unit'],r['source']) for r in csv.DictReader(open('data/analysis/gaze1/split.csv')) if r['side']=='look']; rng.shuffle(ill)
U=set(); N={}
for item,unit,src in ill:
    if len(P)==84: break
    if unit in U or N.get(src,0)>=(17 if src=='kitaoka' else 10): continue
    p=path(item)
    if not p: continue
    try: im=load(p)
    except Exception: continue
    if not new(im): continue
    U.add(unit); N[src]=N.get(src,0)+1; S0.append(sig(im)); P.append(('illusion',item,p,im))
print(N)
V={k:sorted({p for p in glob.glob(f'data/video/{k}/**/*',recursive=True) if os.path.isfile(p) and os.path.getsize(p)>1e7 and 'xMunehiko' not in p}) for k in('ego4d','fpsi')}
for k,vs in V.items():
    n=0
    while n<42:
        v=vs[n%len(vs)] if k=='ego4d' else rng.choice(vs); n+=1
        with av.open(v) as h:
            s=h.streams.video[0]; t=rng.uniform(.05,.95)*float(h.duration/1e6); h.seek(int(t*1e6)); im=next(h.decode(s)).to_image(); im.thumbnail((420,360)); P.append((k,f'{t:.0f}s',v,im))
rng.shuffle(P); F=ImageFont.load_default(20)
with open(O+'key.csv','w',newline='') as f: csv.writer(f).writerows([(i+1,)+p[:3] for i,p in enumerate(P)])
for b in range(0,len(P),12):
    S=Image.new('RGB',(4*430,3*390),(128,128,128)); d=ImageDraw.Draw(S)
    for j,p in enumerate(P[b:b+12]):
        x,y=j%4*430,j//4*390; S.paste(p[3],(x+5,y+26)); d.text((x+5,y+1),str(b+j+1),fill='white',font=F)
    S.save(O+f's{b//12:02d}.png')
print(len(P),{k:len(v) for k,v in V.items()})
