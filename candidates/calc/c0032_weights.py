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
    # ---- 仮定をゆるめる: 順応なし / 明へ順応 / 暗へ順応 の打ち消しの速さ。値は順応なしののこぎり波を1とする。弱まり30%などは例
    B=lambda s,w,n=n: np.real(np.fft.ifft(np.fft.fft(s)*np.exp(-2*(np.pi*np.fft.fftfreq(n)*w)**2)))
    def det(w,p,lag):                          # w=ぼかし, p=べき, lag=縁の幅
        def R(s): z=pos(B(s,w)); d=np.roll(z,-lag)-np.roll(z,lag); return (pos(d)**p).sum()-(pos(-d)**p).sum()
        g=(pos(np.roll(pos(B(img([0,1]),w)),-lag)-np.roll(pos(B(img([0,1]),w)),lag))**p).sum()   # 実際の動きへの反応の代わり: 白黒の縁
        return lambda s:R(s)/g
    def run(nm,ch,ad,stat=1.):
        """ch: [(明の検出器,暗の検出器,wL,wD)], ad: 順応ごとの、各チャンネルの(明,暗)の倍率, stat: 順応時に静止図への反応だけを弱める倍率"""
        def v(s,a,m):
            num=sum(wL*a[i][0]*L(s)+wD*a[i][1]*D(-s) for i,(L,D,wL,wD) in enumerate(ch)); return m*num/sum(wL*a[i][0]+wD*a[i][1] for i,(L,D,wL,wD) in enumerate(ch))
        one=[(1,1)]*len(ch); T={q:np.array([v(F[q],one,1),v(F[q],ad[0],stat),v(F[q],ad[1],stat)]) for q in("のこぎり","つり合いS")}
        z=T["のこぎり"][0]; T={q:t/z for q,t in T.items()}; S_,H_=T["つり合いS"],T["のこぎり"]
        print(f"  {nm:34s} のこぎり {np.round(H_,2)}  つり合い(順応なし=1) {np.round(S_/S_[0],3)}  D_S/D_のこぎり={(S_[1]-S_[2])/(H_[1]-H_[2]):+.2f}")
    print("仮定をゆるめた場合 [順応なし, 明へ順応, 暗へ順応]")
    f1=det(1.5,2,3); one_=[[(.7,1)],[(1,.7)]]
    run("正確な鏡",[(f1,f1,1.2,.8)],one_)
    for nm,D in(("暗のべき 2->2.5",det(1.5,2.5,3)),("暗のべき 2->1.5",det(1.5,1.5,3)),("暗のぼかし 1.5->2.5",det(2.5,2,3)),("暗の縁の幅 3->5",det(1.5,2,5))): run("鏡を破る: "+nm,[(f1,D,1.2,.8)],one_)
    run("交差順応(両方とも弱まる)",[(f1,f1,1.2,.8)],[[(.6,.8)],[(.8,.6)]])
    run("+静止図への反応だけ弱まる(0.5倍)",[(f1,f1,1.2,.8)],one_,.5)
    c1=det(1.5,.4,3)                              # 緩やかな勾配によく反応する検出器(のこぎり波での符号が逆になる)
    print("  勾配型の検出器の符号: のこぎり %.2f、縁型 %.2f"%(c1(F["のこぎり"]),f1(F["のこぎり"])))
    for wd in((1.,1.),(1.2,.8),(.8,1.2)):
        run("+勾配型を足す 重み%s"%(wd,),[(f1,f1,1.3,.7),(c1,c1)+wd],[[(.6,1),(1,1)],[(1,.95),(1,.5)]])
