import numpy as np,glob,os,sys
D=sys.argv[1];z=np.load('data/analysis/seq/seq.npz');ix=np.load('data/analysis/seq/fing_idx.npy');R=z['R'][ix][:120];fs=sorted(glob.glob(f'data/analysis/seq/{D}/*.npz'));N=[os.path.basename(p)[:-4] for p in fs];n=len(N);ang=np.radians(np.arange(6)*60+10);DD=np.stack([np.cos(ang),np.sin(ang)]);E,V=[],{'1/4':[],'1/16':[]}
for p in fs:
    f=np.load(p);P=DD@f['P'];P=P/np.maximum(np.linalg.norm(P,axis=0),1e-9);v=(f['A']*P[0]).sum(-1).reshape(5,2,120);nf=np.mean((f['P']*(DD.T@P)).sum(1));E.append((v[0,0]-v[0,1])/2/nf)
    for a,j in (('1/4',1),('1/16',3)): V[a].append((v[j,0]-v[j+1,0]+v[j,1]-v[j+1,1])/4/nf)
E=np.array(E);V={k:np.array(v) for k,v in V.items()};tri=np.triu_indices(n,1);sim=lambda q:np.corrcoef(q)[tri];print('網',n)
def show(nm,q): s=sim(q);rng=np.random.default_rng(0);C=np.corrcoef(q);B=[];[B.append(np.median(C[np.ix_(b,b)][tri][b[tri[0]]!=b[tri[1]]])) for b in rng.integers(0,n,(1000,n))];print(f'{nm:10s} 似かた 中央 {np.median(s):+.2f} 95%幅',np.percentile(B,[2.5,97.5]).round(2),f'四分位 {np.quantile(s,.25):+.2f}〜{np.quantile(s,.75):+.2f} 逆(負)の組 {(s<0).mean():.2f} | 大きさ(中央) {np.median(abs(q)):.4f} 並びによる散らばり {np.median(q.std(1)):.4f}')
show('錯視(止)',E);[show('動き '+k,v) for k,v in V.items()]
code=sum(np.roll(R,-j,1)*4**j for j in range(3));Fm=np.zeros((120,64));[np.add.at(Fm,(np.arange(120),code[:,j]),1) for j in range(6)];rc=sum(np.roll(R[:,::-1],-j,1)*4**j for j in range(3));[np.add.at(Fm,(np.arange(120),rc[:,j]),-1) for j in range(6)]
h=np.random.default_rng(1).permutation(120);a,b=h[:60],h[60:];C=np.zeros((n,n))
for x,y in ((a,b),(b,a)): W=np.linalg.solve(Fm[x].T@Fm[x]+.3*np.eye(64),Fm[x].T@E[:,x].T);pr=(Fm[y]@W).T;C+=np.corrcoef(pr,E[:,y])[:n,n:]/2
print('指紋: 自分の表で当てる',np.median(np.diag(C)).round(2),'よその表で',np.median(C[~np.eye(n,dtype=bool)]).round(2),'自分が一番',(C.argmax(0)==np.arange(n)).mean().round(2),'(でたらめなら',round(1/n,2),')')
g1=set(range(4,24))|set(range(44,64));G=np.array(['公開' if q[0]=='p' else '前40' if int(q[1:]) in g1 else '新40' for q in N])
for g in ('公開','前40','新40'):
    i=G==g
    if i.sum()>2: t=np.triu_indices(i.sum(),1);print('組',g,i.sum(),'錯視',np.median(np.corrcoef(E[i])[t]).round(2),*[f'動き{k} {np.median(np.corrcoef(v[i])[t]):.2f}' for k,v in V.items()])
