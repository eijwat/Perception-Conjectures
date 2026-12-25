"""GAZE2: 眺める分だけから、北岡以外の作者を先に絵を選び、一覧の絵にする。DBと絵は読むだけ。
使い方: h1_sheets.py  → data/analysis/gaze2/pick.csv と sheet_XX.png。選び方は種を固定した乱数で、出どころごとの上限と、単位(作者・ページ)ごとの上限2。"""
import sqlite3,csv,collections,random,os
from PIL import Image,ImageDraw,ImageFont
O='data/analysis/gaze2/'; c=sqlite3.connect('file:/home/deephp/Claude/illusions/work/illusions.db?mode=ro',uri=True)
R=[r for r in csv.DictReader(open('data/analysis/gaze1/split.csv')) if r['side']=='look']
Q=dict(anstis=45,joi=40,visiome=50,viperlib=50,ntt=30,moillusions=30,opticalillusionnet=25,illusionsindex=22,archimedeslab=16,illusionen=12,commons=20,shapiro=10,ioty=10,sakkon=8,illusionworks=8,arai=8,eyetricks=5,gutenberg=6,openverse=8)
rng=random.Random(20251225); rng.shuffle(R); seen=set(); U=collections.Counter(); n=collections.Counter(); P=[]
for want in(1,0):   # まず説明のある絵
    for r in R:
        s=r['source']
        if s not in Q or n[s]>=Q[s] or r['work'] in seen: continue
        cap=99 if s in('anstis','ntt','arai','shapiro') else 2
        if U[r['unit']]>=cap: continue
        q=c.execute("select i.title,length(coalesce(i.description,'')),m.disk,m.rel_path,coalesce(m.width,0),m.frames from items i join images m on m.sha256=i.image_sha256 where i.id=?",(r['item'],)).fetchone()
        if not q or (q[1]>40)!=bool(want): continue
        p=f'/run/media/deephp/{q[2]}/illusions/{q[3]}'
        if not os.path.exists(p):
            p=f'/run/media/deephp/{q[2]}/{q[3]}'
            if not os.path.exists(p): n['なし']+=1; continue
        seen.add(r['work']); U[r['unit']]+=1; n[s]+=1; P.append((r['item'],s,r['unit'],q[0] or '',q[5] or 1,p))
P.sort(key=lambda x:(x[1],x[2])); 
if __name__=='__main__':
    print(dict(n),len(P)); csv.writer(open(O+'pick.csv','w',newline='')).writerows(P)
    F=ImageFont.load_default(13); W=250; K=24
    for b in range(0,len(P),K):
        S=Image.new('RGB',(6*W,4*(W+16)),(255,255,255)); d=ImageDraw.Draw(S)
        for j,x in enumerate(P[b:b+K]):
            X,Y=j%6*W,j//6*(W+16)
            try:
                im=Image.open(x[5]); 
                if x[4]>1: im.seek(x[4]//3)
                im=im.convert('RGBA'); bg=Image.new('RGBA',im.size,'white'); bg.alpha_composite(im); im=bg.convert('RGB'); im.thumbnail((W-6,W-4),Image.LANCZOS); S.paste(im,(X+3,Y+15))
            except Exception as e: d.text((X+5,Y+60),'ERR '+str(e)[:25],fill='red',font=F)
            d.text((X+3,Y),f'{x[0]} {x[1][:6]} {"mov" if x[4]>1 else ""}',fill='red',font=F)
        S.save(O+f'sheet_{b//K:02d}.png')
