"""FLAT1: 普通の写真・日常の動画のこま・錯視を、同じ「ただの絵」として混ぜる。ラベルも説明も伏せ、番号だけの一覧にする。
答えは data/analysis/flat1/key.csv(読み終えるまで開かない)。眺める分だけ。DB と絵は読むだけ。"""
import csv,glob,hashlib,os,random,sqlite3
import av
from PIL import Image,ImageDraw,ImageFont
O='data/analysis/flat1/'; rng=random.Random(20251225); Image.MAX_IMAGE_PIXELS=None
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
def take(rows,n,kind):
    out,units=[],set()
    for item,unit in rows:
        if unit in units: continue
        p=path(item)
        if not p: continue
        try: im=load(p)
        except Exception: continue
        units.add(unit); out.append((kind,item,p,im))
        if len(out)==n: return out
    return out
bad="i.source<>'bach' and i.id not in(select item_id from item_flags where flag='no_ai_input') and p.picture not in(select f2.picture from picture_files f2 join items j on j.image_sha256=f2.sha256 join item_flags g on g.item_id=j.id where g.flag='no_ai_input')"
ill=[(r['item'],r['unit']) for r in csv.DictReader(open('data/analysis/gaze1/split.csv')) if r['side']=='look']; rng.shuffle(ill)
pho=[(r[0],r[1]) for r in c.execute(f"select i.id,p.picture from picture_labels p join picture_files f on f.picture=p.picture join items i on i.image_sha256=f.sha256 where p.label='not_illusion' and i.source in('openverse','commons') and {bad} order by i.id") if int(hashlib.sha256(('flat|'+str(r[1])).encode()).hexdigest(),16)%2==0]; rng.shuffle(pho)
P=take(ill,60,'illusion')+take(pho,40,'photo')
vids=sorted(p for p in glob.glob('data/video/ego4d/**/*',recursive=True)+glob.glob('data/video/ego4d/*') if os.path.isfile(p) and os.path.getsize(p)>1e7); rng.shuffle(vids)
for v in vids[:20]:
    with av.open(v) as k:
        s=k.streams.video[0]; t=rng.uniform(.1,.9)*float(k.duration/1e6); k.seek(int(t*1e6)); im=next(k.decode(s)).to_image(); im.thumbnail((420,360)); P.append(('ego4d',f'{t:.0f}s',v,im))
rng.shuffle(P); F=ImageFont.load_default(20)
with open(O+'key.csv','w',newline='') as f: csv.writer(f).writerows([(i+1,)+p[:3] for i,p in enumerate(P)])
for b in range(0,len(P),12):
    S=Image.new('RGB',(4*430,3*390),(128,128,128)); d=ImageDraw.Draw(S)
    for j,p in enumerate(P[b:b+12]):
        x,y=j%4*430,j//4*390; S.paste(p[3],(x+5,y+26)); d.text((x+5,y+1),str(b+j+1),fill='white',font=F)
    S.save(O+f's{b//12:02d}.png')
print(len(P),len(ill),len(pho),len(vids))
