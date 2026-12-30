"""別の図で。止まった図(蛇・三段・のこぎり)と本物の動きの、残り方(合計の比)。"""
import numpy as np,glob,os
D='data/analysis/silence/s3sil/';T=open(D+'types.txt').read().split('\n');L=[str(x).split('|') for x in np.load('data/analysis/silence/s3_stim.npz')['label']];fs=sorted(glob.glob(D+'*.npz'));N=[os.path.basename(p)[:-4] for p in fs];Z=[np.load(p) for p in fs];g1=set(range(4,24))|set(range(44,64));G=np.array(['公50' if q[0]=='p' else '前40' if int(q[1:]) in g1 else '新40' for q in N]);n=len(N)
S=np.stack([z['S'] for z in Z]).astype(float).sum(3);A=np.stack([z['A'] for z in Z]).astype(float);P=np.stack([z['pref'] for z in Z]).astype(float)
ang=np.radians([float(l[1]) if l[0][0] in '鋸sc' else 0 for l in L]);pj=np.einsum('nckj,nxj,xk->nck',A,P,np.stack([np.cos(ang),np.sin(ang)]));V={}
for d in ('蛇12','蛇18','三段48','三段207'): V[d]=(S[:,:,[i for i,l in enumerate(L) if l[:2]==[d,'+']]].mean(2)-S[:,:,[i for i,l in enumerate(L) if l[:2]==[d,'-']]].mean(2))/2
V['のこぎり']=pj[:,:,[i for i,l in enumerate(L) if l[0]=='鋸']].mean(2)
for d in ('speed4','speed2','speed1','speed0.25','con0.2','con0.05'): V[d]=pj[:,:,[i for i,l in enumerate(L) if l[0]==d]].mean(2)
B=np.random.default_rng(2).integers(0,n,(3000,n));mo=(V['speed4']/np.abs(V['speed4'][:,0]).mean()+V['speed2']/np.abs(V['speed2'][:,0]).mean())/2;print('網',n,{g:int((G==g).sum()) for g in ('公50','前40','新40')})
for i in range(1,len(T)):
    print('■',T[i])
    for d,v in V.items():
        sg=np.sign(v[:,:1]);f=lambda b:(sg*v)[b,i].sum()/abs(v[b,0]).sum();h=lambda b:mo[b,i].sum()/mo[b,0].sum();w=np.percentile([f(b)-h(b) for b in B],[2.5,97.5]);print(f'   {d:8s} 残り {f(np.arange(n)):.2f} 本物との差の幅 [{w[0]:+.2f},{w[1]:+.2f}] 減った網 {((sg*v)[:,i]<(sg*v)[:,0]).mean():.2f} | もとの向きのそろい {max((v[:,0]>0).mean(),(v[:,0]<0).mean()):.2f} |',*[f'{g} {f(np.where(G==g)[0]):.2f}' for g in ('公50','前40','新40')])
