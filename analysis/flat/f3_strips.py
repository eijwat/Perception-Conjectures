"""FLAT3: 日常の動画を時間ごと読む。1本につき、.2秒おきの5こま + 画面中央の横線1本を20秒間積んだ絵(上から下へ時間) + 縦線1本を20秒間積んだ絵(左から右へ時間)。"""
import csv,glob,os,random
from concurrent.futures import ProcessPoolExecutor
import av,numpy as np
from PIL import Image,ImageDraw,ImageFont
O='data/analysis/flat3/'; SEC=20
def one(a):
    k,v,u=a
    with av.open(v) as h:
        s=h.streams.video[0]; s.thread_type='AUTO'; fps=float(s.average_rate); d=float(h.duration/1e6); t0=u*(d-SEC-2); h.seek(int(t0*1e6)); F=[]; X=[]; Y=[]; n=int(SEC*fps)
        for i,f in enumerate(h.decode(s)):
            if i>=n: break
            im=f.to_ndarray(format='rgb24',width=320,height=int(320*f.height/f.width/2)*2)
            X.append(im[im.shape[0]//2]); Y.append(im[:,160])
            if i%max(1,round(fps*.2))==0 and len(F)<5: F.append(im)
    H=180; r=lambda q,w,h:np.array(Image.fromarray(q).resize((w,h),Image.BILINEAR))
    top=np.hstack([r(f,int(320*H/f.shape[0]) if False else 230,H-20) for f in F])
    x=r(np.array(X),300,H-20); y=r(np.array(Y).transpose(1,0,2),300,H-20)
    return k,v,round(t0,1),np.hstack([top,x,y])
if __name__=='__main__':
    rng=random.Random(3); J=[]
    for k in('ego4d','fpsi'):
        vs=sorted({p for p in glob.glob(f'data/video/{k}/**/*',recursive=True) if os.path.isfile(p) and os.path.getsize(p)>1e7 and 'xMunehiko' not in p}); J+=[(k,v,rng.uniform(.05,.95)) for v in(vs[:] if k=='ego4d' else rng.sample(vs,19))][:23 if k=='ego4d' else 19]
    rng.shuffle(J)
    with ProcessPoolExecutor(6) as p: R=list(p.map(one,J))
    csv.writer(open(O+'key.csv','w',newline='')).writerows([(i+1,)+r[:3] for i,r in enumerate(R)]); f=ImageFont.load_default(16)
    for b in range(0,len(R),7):
        S=Image.new('RGB',(1750,7*180),(128,128,128)); d=ImageDraw.Draw(S)
        for j,r in enumerate(R[b:b+7]): S.paste(Image.fromarray(r[3]),(0,j*180+18)); d.text((3,j*180),str(b+j+1),fill='white',font=f)
        S.save(O+f's{b//7}.png')
    print(len(R))
