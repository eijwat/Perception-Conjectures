"""線形光で面積平均して長辺512以下に縮小(拡大はしない)。GIFは第1コマ+時間情報。中断後は続きから。"""
from common import *
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
import io,subprocess,sys,json
from multiprocessing import Pool
m=load_meta(); N=len(m)
fX,fS,fD=OUT+'cache512.u8',OUT+'cache512.shape.i4',OUT+'cache512.done.u1'
for f,sz in((fX,N*SZ*SZ*3),(fS,N*8),(fD,N)):
    if not os.path.exists(f):
        with open(f,'wb') as g: g.truncate(sz)
def l2s(x): return np.where(x<=0.0031308,12.92*x,1.055*np.clip(x,0,None)**(1/2.4)-0.055)
def load(path,ext):
    if ext=='svg':
        b=subprocess.run(['rsvg-convert','--width','1024','--keep-aspect-ratio','--background-color','white',path],capture_output=True,timeout=60).stdout
        return Image.open(io.BytesIO(b))
    return Image.open(path)
def job(i):
    D=np.memmap(fD,np.uint8,'r+',shape=(N,))
    if D[i]: return None
    X=np.memmap(fX,np.uint8,'r+',shape=(N,SZ,SZ,3)); S=np.memmap(fS,np.int32,'r+',shape=(N,2))
    r=m.iloc[i]; info=dict(i=i)
    try:
        im=load(DISK+r.rel_path,r.ext)
        nf=getattr(im,'n_frames',1); info['nf']=nf
        if im.mode=='CMYK': im=im.convert('RGB')
        if im.mode in('I;16','I','F'): 
            a=np.asarray(im).astype(np.float32); a=(a-a.min())/max(np.ptp(a),1)*255; im=Image.fromarray(a.astype(np.uint8))
        if im.mode in('P','LA','PA','RGBA') or 'transparency' in im.info:
            im=im.convert('RGBA'); bg=Image.new('RGBA',im.size,(255,)*4); bg.alpha_composite(im); im=bg
        im=im.convert('RGB'); w,hh=im.size; s=min(1,SZ/max(w,hh)); W,H=max(1,round(w*s)),max(1,round(hh*s))
        o=np.zeros((SZ,SZ,3),np.uint8)
        for c,ch in enumerate(im.split()):
            a=_=np.asarray(ch)
            if s<1:
                f=Image.fromarray(s2l(a)).resize((W,H),Image.BOX); a=np.round(l2s(np.asarray(f))*255).clip(0,255).astype(np.uint8)
            o[:H,:W,c]=a
        X[i]=o; S[i]=(H,W); D[i]=1; info.update(w=w,h=hh)
    except Exception as e: info['err']=repr(e)[:200]; D[i]=2
    return info
if __name__=='__main__':
    os.nice(10); D=np.memmap(fD,np.uint8,'r',shape=(N,)); todo=np.where(np.array(D)==0)[0].tolist()
    with Pool(4) as P, open(OUT+'cache512.log.jsonl','a') as L:
        for k,x in enumerate(P.imap_unordered(job,todo,chunksize=16)):
            if x: L.write(json.dumps(x,default=int)+'\n')
    D=np.array(np.memmap(fD,np.uint8,'r',shape=(N,))); print('ok',(D==1).sum(),'err',(D==2).sum(),'todo',(D==0).sum())
