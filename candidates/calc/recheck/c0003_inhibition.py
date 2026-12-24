"""C0003 の点検: 事前分布も「反発の項」も持たない、互いに引き算で抑え合う二つの細胞集団。
対象と周囲はそれぞれ細胞集団をもち、入力の強さ g が信頼度を決める(弱い入力=大きい JND)。
r_t = g_t f(th - T) - w g_s k(th - S)、r_s も対称。一定の大きさの雑音を加え、最尤(当てはめ)で読む。
JND は、相手がない時に同じ読み方で測る(雑音の標準偏差)。人のデータではない。
使い方: python -I c0003_inhibition.py"""
import numpy as np
rng=np.random.default_rng(1)
th=np.linspace(-90,90,361); f=lambda x:np.exp(-x**2/2/12**2); k=lambda x:np.exp(-x**2/2/20**2)
grid=np.linspace(-45,45,1801); T0=f(th[None]-grid[:,None]); T0/=np.linalg.norm(T0,axis=1,keepdims=True)
def read(r):                      # 山の形を当てはめて位置を読む(相関が最大の位置)
    c=r@T0.T; i=np.clip(c.argmax(-1),1,len(grid)-2)
    a,b,d=[np.take_along_axis(c,(i+j)[...,None],-1)[...,0] for j in(-1,0,1)]
    return grid[i]+(grid[1]-grid[0])*0.5*(a-d)/(a-2*b+d)
def jnd(g,sd=.35,n=6000): return read(g*f(th)+sd*rng.standard_normal((n,len(th)))).std()
def shifts(gt,gs,w=.03,D=25,N=1):
    t=read((gt*f(th)-w*N*gs*k(th-D))[None])[0]; s=read((gs*f(th)-w*gt*k(th+D))[None])[0]
    return -t,s                    # 相手から離れる向きを正(対象は負の側、周囲は正の側へ)
print('cond  JNDt JNDs  d_t   d_s   ratio  JND^2ratio  d_t/vt - d_s/vs')
R=[]
for name,gt,gs in [('base',1,1),('sur x1.5',1,1/1.5),('sur x2',1,.5),('sur x3',1,1/3),('tar x1.5',1/1.5,1),('tar x2',.5,1),('tar x3',1/3,1)]:
    a,b=jnd(gt),jnd(gs); dt,ds=shifts(gt,gs); R.append((a/b,dt/ds))
    print(f'{name:9s}{a:.2f} {b:.2f} {dt:6.3f} {ds:6.3f} {dt/ds:6.3f} {(a/b)**2:6.3f}  {dt/a**2-ds/b**2:+.3f} (each {dt/a**2:.3f})')
R=np.log(np.array(R)); print('p (slope of log ratio on log JND ratio) = %.2f'%np.polyfit(R[:,0],R[:,1],1)[0])
for N in(1,2,4,8):
    dt,ds=shifts(1,1,N=N); print(f'N={N} d_t={dt:.3f} d_s each={ds:.3f} d_t-N*d_s={dt-N*ds:+.3f}')
