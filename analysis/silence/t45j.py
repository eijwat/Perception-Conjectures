import numpy as np,glob,os
O=[f'T{a}{b}' for a in (4,5) for b in 'abcd']
def rd(d):
    C=open(f'data/analysis/silence/{d}/names.txt').read().split('\n');fs=sorted(glob.glob(f'data/analysis/silence/{d}/*.npz'));return C,[os.path.basename(p)[:-4] for p in fs],np.stack([np.load(p)['R'] for p in fs])
C,N,R=rd('t45')                                       # 網,条件,図18,型8
mv=R[:,:,:12]-np.tile(R[:,:,12:],(1,1,2,1)) if 1 else 0
pr=(mv[:,0,:6]+mv[:,0,6:]).argmax(1)                  # もとの好きな向き(6方向から、網・型ごと)
n=len(N);pref=np.stack([[ [mv[i,c,sp*6+pr[i,t],t] for t in range(8)] for c in range(len(C))] for i in range(n) for sp in (0,1)]).reshape(n,2,len(C),8)
nul=np.stack([[ [mv[i,c,sp*6+(pr[i,t]+3)%6,t] for t in range(8)] for c in range(len(C))] for i in range(n) for sp in (0,1)]).reshape(n,2,len(C),8)
print('網',n)
for c in range(1,len(C)):
    print('■',C[c]);
    for nm,k in (('T4',slice(0,4)),('T5',slice(4,8))):
        for sp,s in enumerate(('速2','速4')):
            a,b=pref[:,sp,c,k].sum(1),pref[:,sp,0,k].sum(1);x,y=(pref-nul)[:,sp,c,k].sum(1),(pref-nul)[:,sp,0,k].sum(1);print(f'  {nm} {s} 好きな向き 比 {np.median(a/b):.3f} 増 {(a>b).mean():.2f} | 好き-逆 比 {np.median(x/y):.3f} 増 {(x>y).mean():.2f}')
if os.path.exists('data/analysis/silence/t45p/names.txt'):
    C,N,_=rd('t45p');F=np.stack([np.load(f'data/analysis/silence/t45p/{q}.npz')['flow'] for q in N]).astype(float);W=np.stack([np.load(f'data/analysis/silence/t45p/{q}.npz')['w'] for q in N]);a=np.radians(np.arange(6)*60+10)[:,None]
    g=np.stack([(F[:,:,s*6:s*6+6,0]*np.cos(a)-F[:,:,s*6:s*6+6,1]*np.sin(a)).mean((2,3)) for s in (0,1)]).mean(0);print('道すじ(読み出しの答えの大きさの比、増えた網)');[print('  ',c,(np.median(g[:,j]/g[:,0])).round(3),(g[:,j]>g[:,0]).mean().round(2),'つながり',np.median(W[:,j-2]).round(4) if j>1 else '') for j,c in enumerate(C)]
