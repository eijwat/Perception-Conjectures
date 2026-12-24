"""C0032 の確認計算。対称性から出る予測が、式どおり働くかの確認だけで、知覚の証拠ではない。
S: 明暗を入れ替えると横ずらしと同じになる四段の列 / A: 入れ替えると鏡映しになる勾配+背景の帯
delta: 明るい側と暗い側の利得差(0 = 対称)。向き +: 右。"""
import numpy as np
N=256; TT=256; f=np.fft.fftfreq(N,1/N); ft=np.fft.fftfreq(TT)
i=np.arange(N); u=(i%64)
def S(a=.35,shift=0.):                 # shift: 明暗のつり合いを崩す一段だけの変更
    v=[-1,-a,1,a+shift]; return np.array([v[k//16] for k in u],float)
def A(b): return np.where(u<40,-1+(2*u+1)/40.,b)   # 暗->明(右向き)
def blur(p,s=3): return np.real(np.fft.ifft(np.fft.fft(p)*np.exp(-2*(np.pi*f*s/N)**2)))
def energy(r):                          # 右-左 の運動エネルギー
    P=np.abs(np.fft.fft2(r))**2*(np.exp(-(np.abs(f)/16)**2))[None,:]; P[:,0]=0
    return float((P*np.sign(-ft[:,None]*f[None,:])).sum()/P.sum())
t=np.arange(TT)[:,None]
def m1(p,d=0.,step=0.):
    """モデル1: コントラストが高いほど速い応答 -> 飽和 -> 明暗の利得 -> 運動エネルギー"""
    c=blur(p)[None,:]; r=c*(1-np.exp(-t/(12+30*np.exp(-np.abs(c)*2.5))))+step*(1-np.exp(-t/25.))
    r=np.tanh(1.5*r); return energy(np.where(r>0,(1+d)*r,(1-d)*r))
def m2(p,on,off):
    """モデル2: 一様な明るさ変化(掛け算)+ 線形の方向選択センサー -> 出力の半波整流の二乗 -> 空間で合計
    Mather & Cavanagh (2026) の要旨にある考えを、私が簡単にしたもの。彼らのコードではない"""
    g=1+.15*(1-np.exp(-t/60.)); s=g*(1+.9*blur(p))[None,:]
    F=np.fft.fft2(s); res=[]
    for d in(1,-1):
        H=(np.sign(-ft[:,None]*f[None,:])==d)*np.exp(-(np.log2(np.maximum(np.abs(f),1e-9)/8)[None,:])**2)*np.exp(-(np.abs(ft)[:,None]/.05)**2)
        # 時間フィルターは滑らかに(低い時間周波数ほど左右の差が小さい)
        H=H*np.abs(ft)[:,None]
        R=np.real(np.fft.ifft2(F*H))[20:230]
        res.append(on*(np.maximum(R,0)**2).sum()+off*(np.maximum(-R,0)**2).sum())
    return (res[0]-res[1])/(res[0]+res[1])
if __name__=="__main__":
    ds=[-.4,-.2,0,.2,.4]; R=lambda v:[round(float(z),5) for z in v]
    print("モデル1  明暗の利得差 delta =",ds)
    print(" S         ",R(m1(S(),d) for d in ds))
    for b in(-1,-.5,0,.5,1): print(f" A 背景{b:+.1f} ",R(m1(A(b),d) for d in ds))
    print(" 一様な光を足す/引く(対称な系)  S",R([m1(S(),0,.5),m1(S(),0,-.5)])," A(灰色)",R([m1(A(0),0,.5),m1(A(0),0,-.5)]))
    print("モデル2  [明だけ, 暗だけ, 暗に偏る(1:2)]")
    for n,p in[("S つり合い",S()),("S +0.15",S(shift=.15)),("S -0.15",S(shift=-.15)),("A 灰色",A(0)),("A 明背景",A(1)),("A 暗背景",A(-1))]:
        print(" ",n,R([m2(p,1,0),m2(p,0,1),m2(p,1,2)]))
