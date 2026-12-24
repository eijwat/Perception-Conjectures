"""C0032 改訂: (1) 低コントラストの試験が使えないことの点検 (2) 明・暗の縁への順応の予測。
モデルの計算で、知覚のデータではない。順応の強さ(利得20%、べき0.3など)は推測。
図: S = 黒,.25,白,.75(偶だけ)  H = 黒,.5,白 の三段(奇だけ)  P = 黒,.13,白,.37  Q = 黒,.63,白,.87(P の明暗入れ替え)"""
import numpy as np
N,PER,TT=240,48,256; f=np.fft.fftfreq(N,1/N); ft=np.fft.fftfreq(TT); t=np.arange(TT)[:,None]
F=dict(S=[0,.25,1,.75],H=[0,.5,1],P=[0,.13,1,.37],Q=[0,.63,1,.87])
def img(L,c=1.): v=c*(2*np.array(L,float)-1); return v[(np.arange(N)%PER)*len(v)//PER]
def blur(p,s=2.5): return np.real(np.fft.ifft(np.fft.fft(p)*np.exp(-2*(np.pi*f*s/N)**2)))
def raw(r):                                   # 右-左の運動エネルギー(割り算しない: コントラストの次数を見るため)
    A=np.abs(np.fft.fft2(r))**2*np.exp(-(np.abs(f)/16)**2)[None,:]; A[:,0]=0
    return float((A*np.sign(-ft[:,None]*f[None,:])).sum()),float(A.sum())
def two(L,c=1.,d=.2,kind="kink",norm=True):
    s=blur(img(L,c))[None,:]; a=np.abs(s) if kind=="kink" else s**2      # 遅れの差(偶): 折れ線か滑らかか
    r=s*(1-np.exp(-t/(12+30*np.exp(-2.5*a))))
    r=np.where(r>0,(1+d)*r,(1-d)*r) if kind=="kink" else r+d*r**2         # 明暗の差(奇): 折れ線か滑らかか
    n,e=raw(r); return n/e if norm else n
def bach(L,c=1.,p=2.,k=1.76):                 # 奇だけ + 輝度のべき
    g=(.5+c*(np.array(L)-.5))**p; return float(np.tanh(k*(g-np.roll(g,-1))).sum())*-1*-1
def curve(L,c=1.,p=2.2,m=.6):                 # 一つの輝度曲線が時間で変わり、第一調和の位相がずれる
    g=.5+c*(np.array(L)-.5); w=np.exp(2j*np.pi*np.arange(len(g))/len(g)); z=lambda v:np.angle((v*w).sum())
    x=z(g+m*g**p*(1-g))-z(g); return float(np.angle(np.exp(1j*x)))
def odd(m,**k): return (m(F["P"],**k)-m(F["Q"],**k))/2
if __name__=="__main__":
    print("(1) 比 S/奇(P,Q の差の半分)、c=1 との比。c=1,.5,.25,.125")
    for n,m,k in(("二成分・折れ線",two,{}),("二成分・滑らか",two,dict(kind="smooth")),("奇だけ+べき2",bach,{}),("一つの曲線",curve,{})):
        r=np.array([m(F["S"],c=c,**k)/odd(m,c=c,**k) for c in(1,.5,.25,.125)]); print(" ",n,np.round(r/r[0],3))
    cs=np.array([.25,.125,.0625])
    e=[abs(two(F["S"],c=c,kind="smooth",norm=False)) for c in cs]; o=[abs(two(F["H"],c=c,kind="smooth",norm=False)) for c in cs]
    print("  滑らかな二成分の次数: S",np.round(np.diff(np.log(e))/np.diff(np.log(cs)),2)," H",np.round(np.diff(np.log(o))/np.diff(np.log(cs)),2))
    print("(2) 順応なし / 明の縁へ順応 / 暗の縁へ順応 と、差の比 D_S/D_H =(S の明-暗)/(H の明-暗)")
    def show(n,m,base,A,B):
        v={q:[m(F[q],**x) for x in(base,A,B)] for q in F}
        print(" ",n,{q:np.round(np.array(z)/max(abs(v["S"][0]),1e-9),3).tolist() for q,z in v.items()},"D_S/D_H=%.3f"%((v["S"][1]-v["S"][2])/(v["H"][1]-v["H"][2])))
    for kd in("kink","smooth"):
        for d in(0,.1,.3): show(f"二成分 {kd} もとの明暗差{d}",two,dict(d=d,kind=kd),dict(d=d-.2,kind=kd),dict(d=d+.2,kind=kd))
    show("奇だけ+べき",bach,dict(p=2.),dict(p=1.7),dict(p=2.3))
    show("奇だけ+べき 1.5",bach,dict(p=1.5),dict(p=1.2),dict(p=1.8))
    for p in(1.5,2.2,3): show(f"一つの曲線 {p}",curve,dict(p=p),dict(p=p-.3),dict(p=p+.3))
