"""C0032 第3版: 明の縁・暗の縁の検出器の重み (wL, wD) だけで、つり合い図形 S は動くか。計算だけで、知覚のデータではない。
暗の検出器は、明の検出器の明暗を入れ替えたもの(ほかは同じ)と仮定: V = wL*R(I) + wD*R(-I)。R は右向き-左向き。
打ち消しの速さは V/(wL+wD) に比例すると仮定。検出器の数値は例で、原著のコードではない。"""
import numpy as np
n=48; X=np.arange(n)
def img(v): return 2*np.array(v,float)[(X*len(v))//n]-1
saw=-1+2*(X+.5)/n
F=dict(つり合いS=img([0,.25,1,.75]),三段H=img([0,.5,1]),のこぎり=saw,入替P=img([0,.13,1,.37]),入替Q=img([0,.63,1,.87]))
k=np.exp(-.5*((np.minimum(X,n-X))/1.5)**2); k/=k.sum(); bl=lambda s:np.real(np.fft.ifft(np.fft.fft(s)*np.fft.fft(k)))
pos=lambda z:np.maximum(z,0)
def step(s):          # 縁の段差の大きさだけに反応(明るさの位置によらない)
    s=bl(s); d=np.roll(s,-3)-np.roll(s,3); return (pos(d)**2).sum()-(pos(-d)**2).sum()
def split(s,p=2):     # 灰色より明るい部分だけを受け取ってから、縁の段差に反応
    s=pos(bl(s)); d=np.roll(s,-3)-np.roll(s,3); return (pos(d)**p).sum()-(pos(-d)**p).sum()
def t4(s):            # 三つの枝をもつ T4 型の簡略版(片側の暗で抑制、中央の明で興奮、反対側の明で抑制)
    s=bl(s)
    def r(a,b): g1,g2,g3=.3*pos(-a),.1*pos(s),.3*pos(b); return pos((60*g2-30*(g1+g3))/(1+g1+g2+g3))**2
    a,b=np.roll(s,4),np.roll(s,-4); return (r(b,a)-r(a,b)).sum()
if __name__=="__main__":
    W=[(1,1),(1.3,.7),(.7,1.3),(1,0),(0,1)]; print("(wL,wD) =",W)
    for nm,R in(("段差だけ",step),("明暗を分けてから(2乗)",split),("明暗を分けてから(1乗)",lambda s:split(s,1)),("T4型の簡略版",t4)):
        print(nm)
        for q,s in F.items(): print("   ",q,[round(float((a*R(s)+b*R(-s))/(a+b)),3) for a,b in W])
