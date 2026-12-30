"""引数: 網の組(p n1 n2)。型ごとに、蛇と本物の動きの残り方。"""
import numpy as np,glob,os,sys
D='data/analysis/silence/s2sil/';T=open(D+'types.txt').read().split('\n');g1=set(range(4,24))|set(range(44,64))
def lab(q): return 'p' if q[0]=='p' else 'n1' if int(q[1:]) in g1 else 'n2'
want=sys.argv[1:] or ['p','n1'];fs=[p for p in sorted(glob.glob(D+'*.npz')) if lab(os.path.basename(p)[:-4]) in want];N=[os.path.basename(p)[:-4] for p in fs];G=np.array([lab(q) for q in N])
Z=[np.load(p) for p in fs];S=np.stack([z['S'] for z in Z]).astype(float);M=np.stack([z['M'] for z in Z]).astype(float)     # 網,型,図9,8 / 網,型,4,8
def sig(k): s=S[:,:,:,k].sum(3).reshape(len(N),len(T),3,3);return (s[:,:,:,0]-s[:,:,:,1]).mean(2)/2,M[:,:,:,k].sum(3)
s,m=sig(slice(0,8));s4,m4=sig(slice(0,4));s5,m5=sig(slice(4,8))
if __name__=='__main__':
    print('網',len(N),{g:int((G==g).sum()) for g in set(G)},'もと 蛇の向き 正',(s[:,0]>0).mean().round(2),'中央',np.median(s[:,0]),'T4',np.median(s4[:,0]),(s4[:,0]>0).mean().round(2),'T5',np.median(s5[:,0]),(s5[:,0]>0).mean().round(2),'動き(2,4,.5,薄)',np.median(m[:,0],0).round(3))
    rs=s/s[:,:1];rm=m/m[:,:1];mv=(rm[:,:,0]+rm[:,:,1])/2;d=rs-mv
    print('型 | 本物(2,4) 遅い.5 薄い | 蛇 | 蛇-本物 四分位 | 同符号 p n1');O=np.argsort(-abs(np.median(d,0)))
    for i in O:
        if i==0 or np.median(mv[:,i])<.7: continue
        c=[max((d[G==g,i]>0).mean(),(d[G==g,i]<0).mean()) for g in want];print(f'{T[i]:9s}| {np.median(mv[:,i]):.2f} {np.median(rm[:,i,2]):.2f} {np.median(rm[:,i,3]):.2f} | {np.median(rs[:,i]):.2f} | {np.quantile(d[:,i],[.25,.5,.75]).round(2)} |',*np.round(c,2),*[f'{np.median(d[G==g,i]):.2f}' for g in want])
        if abs(np.median(d[:,i]))<.04: break
