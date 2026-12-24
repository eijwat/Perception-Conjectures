"""線が二本に見える図(Anstis & Cavanagh 2021): 標準の模型は、報告(位相ずれ=二本、明暗反転=一本)を出せるか。
横縞の地に縦の帯。幅=縞の太さ(半周期)。周辺視=広い受容野。帯を横切る縞エネルギーに「谷・山・谷」(二つの谷=二本)が出るかを数える。
線形→エネルギー / 整流→再びエネルギー(二次) / 縁の強さ(符号なし)→エネルギー"""
import numpy as np; from scipy.ndimage import gaussian_filter as G
N,P=960,40 # 1周期40px
y,x=np.mgrid[:N,:N]; x=x-N/2+.5
def wave(k,yy,duty=.2):
    t=(yy/P)%1
    return {'方形波(図1)':np.where(t<.5,1.,-1.),'細線(図3)':np.where(t<duty,-1.,1.),'のこぎり(図4)':2*t-1}[k]
def fig(k,op,w):
    a=wave(k,y); b=-a if op=='明暗反転' else wave(k,y+P/2); return np.where(abs(x)<w/2,b,a)
def energy(im,f,s): # 縦向き周波数 f(周/P) の複素の振幅。s=受容野の広さ(px)
    c=np.exp(-2j*np.pi*f*y/P); z=(im-im.mean())*c; return np.hypot(G(z.real,s),G(z.imag,s))
def idx(E):
    m=E[N//4:3*N//4].mean(0); bg=m[N//4]; c=m[N//2-1:N//2+1].mean(); lo=m[N//2-150:N//2].min(); return (c-lo)/bg, lo/bg # 真ん中の山の高さ, 谷の深さ
print('中央の山の高さ(0=谷は一つ=一本, 正=谷が二つ=二本)')
for w in(20,80):
  print('帯の幅',w,'px(縞の太さ20px)',' 報告は幅20で: 方形=二本, 位相ずれ=二本, 明暗反転(細線・のこぎり)=一本。幅80=二本に見えない')
  for k in('方形波(図1)','細線(図3)','のこぎり(図4)'):
    for op in('位相ずれ','明暗反転'):
        im=fig(k,op,w); r={}
        for s in(4,6,8,12,20): 
            r[s]=[round(idx(energy(im,1,s))[0],2)]
            z=G(im,2.); r[s].append(round(idx(energy(abs(z-G(im,20.)),1,s))[0],2))
            g=abs(np.gradient(G(im,2.),axis=0)); f=2 if k.startswith('方') else 1; r[s].append(round(idx(energy(g,f,s))[0],2))
        print('  ',k,op,' 受容野(px):[線形,整流,縁の強さ]',r)
# --- 作者の実際の動画のコマ(斜めの縞)。理想化した上の図は横縞だったので、こちらを主に見る。コマは data/literature/explorer_r3/ld_frames
import os; from PIL import Image
S='/home/deephp/Claude/Perception-Conjectures/data/literature/explorer_r3/ld_frames/'
if os.path.exists(S+'g01-01.png'):
  print('\n実際のコマ: 中央の山の高さ(正=谷が二つ=二本)[線形,整流,縁の強さ] 受容野(px, 帯の幅は約20px)')
  for fn,rep in(('g01-01','正弦波(二本)'),('g03-02','細線・明暗反転(一本)'),('g03-08','細線・位相ずれ(二本)'),('g04-02','のこぎり・明暗反転(一本)'),('g04-08','のこぎり・位相ずれ(二本)')):
    im=np.array(Image.open(S+fn+'.png').convert('L'),float)/255; n=500; yy,xx=np.mgrid[:n,:n]
    def pk(z): # 帯のない左側から主な縞の周波数を求める
        w=z[:,:220]-z[:,:220].mean(); w=w*np.hanning(500)[:,None]*np.hanning(220)[None]; F=abs(np.fft.rfft2(w,(2000,2000))); F[:8,:8]=0; F[-8:,:8]=0; a,b=np.unravel_index(F.argmax(),F.shape); return (a if a<1000 else a-2000)/2000,b/2000
    def en(z,s):
        fy,fx=pk(z); c=(z-z[:,:200].mean())*np.exp(-2j*np.pi*(fy*yy+fx*xx)); E=np.hypot(G(c.real,s),G(c.imag,s))[110:400].mean(0); bg=E[100:180].mean(); c0=E[246:254].mean(); L=E[228:248].min(); R_=E[252:272].min(); return round(float((c0-max(L,R_))/bg),2), round(1/np.hypot(fy,fx),1)
    g1=G(im,1.5); r={}
    for s in(4,6,8,12): r[s]=[en(z,s)[0] for z in(im,abs(g1-G(im,20.)),np.hypot(*np.gradient(g1)))]
    print('  ',rep,'周期',[en(z,6)[1] for z in(im,abs(g1-G(im,20.)),np.hypot(*np.gradient(g1)))],r)
  print('  明るい側・暗い側を分けた通り道 [明,暗,縁の明るい側,縁の暗い側]')
  for fn,rep in(('g01-01','正弦波(二本)'),('g03-02','細線・明暗反転(一本)'),('g03-08','細線・位相ずれ(二本)'),('g04-02','のこぎり・明暗反転(一本)'),('g04-08','のこぎり・位相ずれ(二本)')):
    im=np.array(Image.open(S+fn+'.png').convert('L'),float)/255; d=G(im,1.5)-G(im,20.); h=G(im,1.5)-G(im,3.); r={}
    for s in(4,6,8,12): r[s]=[en(z,s)[0] for z in(np.maximum(d,0),np.maximum(-d,0),np.maximum(h,0),np.maximum(-h,0))]
    print('  ',rep,r)
