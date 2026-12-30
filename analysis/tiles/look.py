import numpy as np,glob,os,sys
D='data/analysis/tiles/';Z=np.load(D+'tiles.npz');R,mir,zero,chir,asym,rep=[Z[k] for k in ('R','mir','zero','chir','asym','rep')]
fs=sorted(glob.glob(D+'out/*.npz'));N=[os.path.basename(p)[:-4] for p in fs];ang=np.radians(np.arange(6)*60+10);DD=np.stack([np.cos(ang),np.sin(ang)])
w=1<<np.arange(16);code=lambda X:(X.reshape(len(X),16).astype(int)*w).sum(1);canon=lambda X:np.min([code(np.roll(X,(i,j),(1,2))) for i in range(4) for j in range(4)],0);inv=np.searchsorted(rep,canon(1-R))
idx=lambda t:int(np.searchsorted(rep,canon(np.array([[[c=='#' for c in r] for r in t]]))[0]));fl=idx(['##..','.##.','..##','#..#']);st=lambda i:' '.join(''.join('#' if v else '.' for v in r) for r in R[i])
def sig(p,k=slice(0,8)):
    z=np.load(p);P=DD@z['P'];P=P/np.maximum(np.linalg.norm(P,axis=0),1e-9);v=(z['A'][:,k]*P[0,k]).sum(1);d=(v-v[mir])/2;return d
Q=np.stack([sig(p) for p in fs]);nf=Q[:,fl].copy();Q/=nf[:,None]
if __name__=='__main__':
    print('網',len(N),'流れるタイルの答え',nf.round(2));m=Q.mean(0);ag=np.maximum((Q>0).mean(0),(Q<0).mean(0));half=np.arange(len(rep))<mir;c=chir&half
    print('網どうしの似かた(全タイル)',np.median(np.corrcoef(Q[:,c])[np.triu_indices(len(N),1)]).round(3),'ゼロ組だけ',np.median(np.corrcoef(Q[:,c&zero])[np.triu_indices(len(N),1)]).round(3))
    X=np.stack([asym[:,1],asym[:,3]-0,asym[:,2]],1).astype(float);b=np.linalg.lstsq(X[c],m[c],rcond=None)[0];print('二点で説明できる割合',(np.corrcoef(X[c]@b,m[c])[0,1]**2).round(3),'係数',b.round(4))
    z=c&zero;print('ゼロ組',z.sum(),'そろい95%以上',(ag[z]>=.95).sum(),'大きさ中央',np.median(abs(m[z])).round(3),'最大',abs(m[z]).max().round(3),'| 二点あり組の大きさ中央',np.median(abs(m[c&~zero])).round(3))
    od,ev=(m-m[inv])/2,(m+m[inv])/2;print('ゼロ組: 白黒反転で逆になる分',np.sqrt((od[z]**2).mean()).round(4),'同じ分',np.sqrt((ev[z]**2).mean()).round(4))
    print('--- ゼロ組で強い順(向き 右+)');[print(st(i),f'{m[i]:+.2f} そろい {ag[i]:.2f} 反転図 {m[inv[i]]:+.2f}') for i in sorted(np.where(z&(ag>=.95))[0],key=lambda i:-abs(m[i]))[:24]]
    E=(Q+Q[:,inv])/2;ae=np.maximum((E>0).mean(0),(E<0).mean(0));print('--- ゼロ組で、反転しても同じ向き(四点以上)');[print(st(i),f'{E[:,i].mean():+.2f} そろい {ae[i]:.2f}') for i in sorted(np.where(z&(ae>=.95)&(np.arange(len(rep))<=inv))[0],key=lambda i:-abs(E[:,i].mean()))[:16]]
    pr=X@b;print('--- 二点の計算と逆に、そろって答える');[print(st(i),f'網 {m[i]:+.2f} 二点 {pr[i]:+.2f} そろい {ag[i]:.2f}') for i in sorted(np.where(c&(ag>=.95)&(m*pr<0)&(abs(pr)>.05))[0],key=lambda i:-abs(m[i]))[:16]]
