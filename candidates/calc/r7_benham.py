"""主観色: 『色の条件つき平均』が4コマのこまで何を予測するか。作り物の場面(四角が通る)。網なし。人のデータではない。"""
import numpy as np, itertools
cyc=lambda s:min(s[i:]+s[:i] for i in range(4))
print('各点の4コマの列: 内の弧 KKKW, 外の弧 KKWK -> 巡回で同じか',cyc('KKKW')==cyc('KKWK'),'; 地 KKWW')
print('=> 一点の時間変化だけから色を決める規則では、1周期の平均の色は2種類の弧で必ず同じ。周りとの位相が要る。')
def sim(q_od,q_bd,rho_l,n=2_000_000,seed=0,vm=3,wm=4,noise=.06):
    """物の色=+1, 背景の色=0 を平均とし、暗い面の色に rho_l を足す。q_od,q_bd=物,背景が暗い確率。中心1点と周り1点の3コマ"""
    r=np.random.default_rng(seed); w=r.uniform(.5,wm,n); v=r.uniform(.2,vm,n)*r.choice([-1,1],n); x0=r.uniform(-8,8,n)
    d=r.uniform(.3,2,n); par=r.random(n)<.5   # 周りの点: 動く向きに並ぶか、直交(半分の確率で物の外)
    out=r.random(n)<.5; od=r.random(n)<q_od; bd=r.random(n)<q_bd
    C=[];S=[]
    for t in(-2,-1,0):
        x=x0+v*t; c=abs(x)<w/2; s=np.where(par,abs(x-d)<w/2,c&~out)
        f=lambda m:np.where(r.random(n)<noise,r.random(n)<.5,np.where(m,od,bd))
        C.append(f(c));S.append(f(s)); 
    col=c*1.+rho_l*(np.where(c,od,bd)-.5)
    key=sum(a.astype(int)<<i for i,a in enumerate(C+S))
    m=np.bincount(key,col,64)/np.maximum(np.bincount(key,minlength=64),1)
    k=lambda c,s:sum((ch=='K')<<i for i,ch in enumerate(c+s))
    inv=str.maketrans('KW','WK')
    A,B=('KKK','KKW'),('KWK','KWW')       # 弧が出ているコマで終わる3コマ(中心, 周り)
    f=lambda p:m[k(*p)]-col.mean()
    I=lambda p:(p[0].translate(inv),p[1].translate(inv))
    return f(A),f(B),f(I(A)),f(I(B)),f(('KKK','WWW')),f(('WWW','KKK'))
print('値=(弧が出ているコマで予測される色)-(全体の平均)。正=物の色の側')
print('世界                                      黒弧1  黒弧2  白弧1  白弧2 | 弧の差: 黒 / 白')
for name,a in {'明暗が対等(物も背景も暗さ半々)':(.5,.5,0),'物は暗いことが多い(0.7/0.3)':(.7,.3,0),'物は明るいことが多い(0.3/0.7)':(.3,.7,0),
               '明暗が対等+暗い面は色が+0.5':(.5,.5,.5)}.items():
    r=sim(*a); print('%-28s'%name,' '.join('%+.2f'%x for x in r[:4]),'| %+.2f / %+.2f'%(r[0]-r[1],r[2]-r[3]),'| 止まった黒線・白線 %+.2f %+.2f'%r[4:])

print('向きの頑健さ: 速さの上限・物の幅の上限・雑音を変えたときの 弧の差(黒/白)')
for q in ((.7,.3),(.3,.7)):
    print(q,[ '%+.2f/%+.2f'%(r[0]-r[1],r[2]-r[3]) for vm in(1.5,3,6) for wm in(2,6) for nz in(.02,.15) for r in [sim(*q,0,1_000_000,1,vm,wm,nz)]])
