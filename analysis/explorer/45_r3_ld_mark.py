"""「二本の印」の定義(要約統計の計算の前に固定。原図と著者の図1だけで目盛りを合わせた)
著者の言葉「三つの縦の縁」をそのまま数える。
 1 縞の向きにそって絵をずらし、地の縞を左右に一定にする: J(x,u)
 2 縦の縁の強さ B(x)=uについての二乗平均の平方根[J(x+1.5)−J(x−1.5)]
 3 帯の中心から±(帯の幅×1.5)の中で、原図のBの最大値の25%以上の突出(prominence)を持つ山を、間隔3px以上で数える
 山3つ以上=「二本」 山2つ=「一本」 山0〜1=「帯が見えない」
副の印(前回の指標): 縞の線形エネルギーの中央の山の高さ。原図でも全条件で正なので、判定には使わず、値だけ出す"""
import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as G, map_coordinates as mc; from scipy.signal import find_peaks
D='/home/deephp/Claude/Perception-Conjectures/data/literature/explorer_r3/'; FR=[('正弦波・位相ずれ','g01-01',1),('細線・明暗反転','g03-02',0),('細線・位相ずれ','g03-08',1),('のこぎり・明暗反転','g04-02',0),('のこぎり・位相ずれ','g04-08',1)]
def load(fn): # 2分の1に縮め、帯を中央にした128x128。元の動画は500px
    a=np.array(Image.open(D+f'ld_frames/{fn}.png').convert('L'),float)/255; a=a.reshape(250,2,250,2).mean((1,3)); return a[61:189,61:189]
def freq(z):
    n=z.shape[0]; w=z[:,:n//2-8]; w=(w-w.mean())*np.hanning(n)[:,None]*np.hanning(w.shape[1])[None]; F=abs(np.fft.rfft2(w,(2048,2048))); F[:60,:60]=0; F[-60:,:60]=0; a,b=np.unravel_index(F.argmax(),F.shape); return (a if a<1024 else a-2048)/2048,b/2048
def prof(z,f): # 縁の強さ
    fy,fx=f; n=z.shape[0]; xs=np.arange(14,n-14.); m=int(abs(fx/fy)*(n/2))+0; sl=-fx/fy; per=1/abs(fy); us=np.arange(0,2*per,1.) # 2周期ぶん
    c=n/2-.5; out=[]
    def J(x): 
        r=[]
        for u in us: r.append(mc(z,[(c-per+u+sl*(x-c)),x],order=1,mode='nearest'))
        return np.array(r)
    B=np.sqrt(((J(xs+1.5)-J(xs-1.5))**2).mean(0)); return xs-c,B
def count(z,f,w,ref):
    x,B=prof(z,f); k=abs(x)<=1.5*w; p,_=find_peaks(np.r_[0,B[k],0],prominence=.25*ref,distance=3); return len(p),B[k],x[k][np.clip(p-1,0,k.sum()-1)]
def oldidx(z,f,s=3.):
    n=z.shape[0]; y,x=np.mgrid[:n,:n]; c=(z-z[:,:40].mean())*np.exp(-2j*np.pi*(f[0]*y+f[1]*x)); E=np.hypot(G(c.real,s),G(c.imag,s))[30:98].mean(0); m=n//2; return (E[m-2:m+2].mean()-max(E[m-11:m-1].min(),E[m+1:m+11].min()))/E[20:40].mean()
if __name__=='__main__':
    for nm,fn,two in FR:
        z=load(fn); f=freq(z); x,B=prof(z,f); r=B[abs(x)<15].max(); c=count(z,f,10,r); print(nm,'周波数',np.round(f,4),'周期',round(1/np.hypot(*f),1),'山',c[0],'位置',c[2],'前の指標',round(oldidx(z,f),2),'地のBの平均/最大',round(B[abs(x)>25].mean()/r,2))
    a=np.array(Image.open(D+'ld_fig1.jpg').convert('L'),float)/255; a=a[100:260,65:225]; f=freq(a); x,B=prof(a,f); print('著者の図1(実際に二本) 山',count(a,f,20,B[abs(x)<30].max())[0::2])
