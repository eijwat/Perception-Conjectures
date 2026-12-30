"""動きの錯視の図を作る。1本50コマ(1コマ20ms)。out: data/analysis/pairs/stim.npz X(本,50,721)、label(錯視|条件|符号や角度)
どれも、向きや傾きを入れかえた組をふくむ(網の片寄りを差で消すため)。長さの単位は画素、13画素が目の粒1つ。"""
import sys;sys.path.insert(0,'analysis/same')
from fv import *
from scipy.ndimage import gaussian_filter,map_coordinates
from concurrent.futures import ThreadPoolExecutor
N=382;T=50;m0=(N-1)/2;g=np.random.default_rng(20261231);Y,X=np.mgrid[:N,:N]-m0;P=np.hypot(X,Y)
def tex():
    z=gaussian_filter(g.normal(size=(800,800)),14,mode='wrap');z/=z.std();return 1/(1+np.exp(-2*z))
TX=[tex() for _ in range(6)];TY=[tex() for _ in range(6)]
sm=lambda im:gaussian_filter(im,1.2)
def tr(t,a,d): return map_coordinates(t,[Y+m0-d*np.sin(a),X+m0-d*np.cos(a)],order=1,mode='grid-wrap')
J=[]                                   # (名前, 関数 f->絵)
add=lambda n,f:J.append((n,f))
# 1 ピンナ: 傾いた棒の輪2つ。拡大(+)と縮小(-)。最大の速さは外の輪で約2画素/コマ
def pinna(tilt,s,ph):
    def F(f):
        z=np.exp(s*.016*(f-20)) if f<40 else np.exp(s*.016*20);im=np.full((N,N),.5)
        for r0,n,L,w in ((70,8,34,14),(125,14,42,16)):
            for k in range(n):
                th=2*np.pi*k/n+ph;cx,cy=r0*z*np.cos(th),r0*z*np.sin(th);a=th+np.radians(tilt);u=(X-cx)*np.cos(a)+(Y-cy)*np.sin(a);v=-(X-cx)*np.sin(a)+(Y-cy)*np.cos(a)
                im[(abs(u)<L*z/2)&(abs(v)<w*z/2)]=float(k%2)
        return sm(im)
    return F
for ph in (0,.13,.26):
    for s in (1,-1):
        for tl in (35,-35,0): add(f'pinna|{tl}|{s}',pinna(tl,s,ph))
# 2 床屋の看柱: 縞の動き(法線の向き a)を、横長・縦長・正方形の窓で
def barber(a,wx,wy):
    a=np.radians(a);W=(abs(X)<wx/2)&(abs(Y)<wy/2);return lambda f:sm(np.where(W,.5+.5*np.sin(2*np.pi*(X*np.cos(a)+Y*np.sin(a)-4*f)/52),.5))
for a in (45,135,225,315):
    for n,wx,wy in (('横',312,78),('縦',78,312),('正',156,156)): add(f'barber|{n}|{a}',barber(a,wx,wy))
# 3 足踏み: 縞(周期104)の上を長さ104の板が動く
def foot(lv,s,ph,bg):
    B=np.where(((X+ph)%104)<52,.0,1.) if bg else np.full((N,N),.5)
    def F(f):
        x0=s*(4*f-100);return sm(np.where((abs(X-x0)<52)&(abs(Y)<40),lv,B))
    return F
for lv in (.15,.85):
    for s in (1,-1):
        for ph in (0,52): add(f'foot|縞{lv}|{s}',foot(lv,s,ph,1))
        add(f'foot|灰{lv}|{s}',foot(lv,s,0,0))
# 4 誘導運動: まん中の円は止まり、周りが動く
for k in range(6):
    a=np.radians(60*k+10)
    for n,v in (('動',4),('止',0)): add(f'induce|{n}|{60*k+10}',(lambda k,a,v:lambda f:np.where(P<50,TY[k][:N,:N],tr(TX[k],a,v*f)))(k,a,v))
# 5 残効: 32コマ動いて止まる
for k in range(6): a=np.radians(60*k+10);add(f'mae|動|{60*k+10}',(lambda k,a:lambda f:tr(TX[k],a,4*min(f,31)))(k,a))
# 6 基本波ぬき: 周期104を4分の1ずつ、5コマごとに
def mf(a,full):
    a=np.radians(a)
    def F(f):
        p=2*np.pi*(X*np.cos(a)+Y*np.sin(a)-26*(f//5))/104;q=np.sign(np.sin(p))-(0 if full else 4/np.pi*np.sin(p));return sm(.5+.35*q)
    return F
for a in (0,90,180,270):
    for n,b in (('ぬき',0),('あり',1)): add(f'mf|{n}|{a}',mf(a,b))
# 7 重ねた縞(type II): 本当の動き(IOC)は a 度、速さ4。二つの縞の法線は a+20s, a+55s
def plaid(a,s,d1,d2):
    q=[np.radians(a+s*d) for d in (d1,d2)];v=[4*np.cos(np.radians(d)) for d in (d1,d2)]
    return lambda f:sm(.5+.25*sum(np.sin(2*np.pi*(X*np.cos(t)+Y*np.sin(t)-u*f)/52) for t,u in zip(q,v)))
for a in (0,90,180,270):
    for s in (1,-1): add(f'plaid|II{s}|{a}',plaid(a,s,20,55))
    add(f'plaid|I|{a}',plaid(a,1,-50,50))
# 8 オオウチ: 中は横長、外は縦長のれんが。全体が斜めに動く
def ouchi(a,iso,sw):
    a=np.radians(a)
    def F(f):
        x,y=X-3*f*np.cos(a),Y-3*f*np.sin(a);p=np.hypot(x+3*20*np.cos(a),y+3*20*np.sin(a))<75
        A,B=(72,26) if not iso else (43,43);h=lambda u,v:((np.floor(x/u)+np.floor(y/v))%2);c,o=h(A,B),h(B,A);return sm(np.where(p,o if sw else c,c if sw else o))
    return F
for a in (45,135,225,315):
    for sw in (0,1): add(f'ouchi|{"縦中" if sw else "横中"}|{a}',ouchi(a,0,sw))
    add(f'ouchi|正|{a}',ouchi(a,1,0))
if __name__=='__main__':
    torch.set_num_threads(1)
    def go(j): ims=np.stack([j[1](f) for f in range(T)]);return EYE(torch.tensor(ims,dtype=torch.float32)[:,None]).reshape(T,-1).numpy()
    from multiprocessing import get_context
    with ThreadPoolExecutor(5) as ex: R=list(ex.map(go,J))
    X_=np.stack(R).astype('f4');np.savez('data/analysis/pairs/stim.npz',X=X_,label=[j[0] for j in J]);print(X_.shape,X_.min(),X_.max())
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    want=['pinna|35|1','barber|横|45','barber|縦|45','foot|縞0.15|1','induce|動|10','mf|ぬき|0','plaid|II1|0','ouchi|横中|45'];nm=[j[0] for j in J];fig,ax=plt.subplots(3,8,figsize=(20,8))
    c=rc()
    for q,w in enumerate(want):
        i=nm.index(w)
        for r,f in enumerate((10,24)): ax[r,q].imshow(J[i][1](f),cmap='gray',vmin=0,vmax=1);ax[r,q].axis('off')
        ax[2,q].scatter(c[:,1],-c[:,0],c=X_[i,24],cmap='gray',vmin=0,vmax=1,s=14);ax[2,q].axis('off');ax[2,q].set_aspect('equal')
    plt.tight_layout();plt.savefig('data/analysis/pairs/look.png',dpi=60)
