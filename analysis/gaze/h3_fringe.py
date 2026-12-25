"""GAZE2: 縁の帯の輝度(sRGB値)を、横一行で読み、地・縁の並びを出す。DBと絵は読むだけ。"""
import sqlite3,os,numpy as np; from PIL import Image
c=sqlite3.connect('file:/home/deephp/Claude/illusions/work/illusions.db?mode=ro',uri=True)
for i in(13484,13431,13432,19644):
    q=c.execute("select m.disk,m.rel_path from items i join images m on m.sha256=i.image_sha256 where i.id=?",(i,)).fetchone(); p=f'/run/media/deephp/{q[0]}/illusions/{q[1]}'
    a=np.array(Image.open(p).convert('L')).astype(int); r=a[a.shape[0]//2]; bg=np.bincount(r).argmax(); e=np.flatnonzero(abs(r-bg)>12); g=np.split(e,np.flatnonzero(np.diff(e)>3)+1)
    print(i,'地',bg,'縁の束(左から x始, 左端側の値→右端側の値)'); print('   ',[(int(k[0]),r[k].tolist()[::max(1,len(k)//6)]) for k in g[:7]])
