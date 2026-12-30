"""固定した読み方で一度だけ判定。引数 test なら公開0〜2の再現だけ。"""
import sys,io,contextlib,os
TEST='test' in sys.argv;sys.argv=['x','old']
with contextlib.redirect_stdout(io.StringIO()): exec(open('analysis/func/confirm.py').read())
c=np.load('data/analysis/func/flip_000.npz')['rc'];cy,cx=c[:,0],c[:,1];rr=np.hypot(cx,cy);M0=(rr>=.35*rr.max())&(rr<=.98*rr.max());th=np.degrees(np.arctan2(cy,cx))%360
sg=np.stack([1-2*((((th-p*60)%360)//30).astype(int)%2) for p in (0,1/3,2/3)])
def m3(f):
    t=((f[:,0]*-cy-f[:,1]*cx)/np.maximum(rr,1)).reshape(3,3,-1)[:,:,M0];g=(t[:,0]-t[:,1]).mean()/2
    return (t[:,2]*sg[:,M0]).mean(),abs(t[:,2]).mean(),g,(abs(t[:,0]).mean()+abs(t[:,1]).mean())/2
if TEST:
    for i in range(3):
        q=f'data/analysis/func/flip12/p{i:02d}.npy'
        if os.path.exists(q): print(i,abs(np.load(q)-np.load(f'data/analysis/func/flip_{i:03d}.npz')['f'][9:]).max(),np.round(m3(np.load(q)),4))
    sys.exit()
from scipy.stats import rankdata
def pc(u,v,z): u,v,z=map(rankdata,(u,v,z));e=lambda a:a-np.polyval(np.polyfit(z,a,1),z);return np.corrcoef(e(u),e(v))[0,1]
for lab,k,ids,th0 in (('公開50','p',range(50),.28),('前40','n',list(range(4,24))+list(range(44,64)),.31),('新40','n',list(range(24,40))+list(range(64,88)),.31)):
    QQ=np.array([m3(np.load(f'data/analysis/func/flip12/{k}{i:02d}.npy')) for i in ids]);l0=np.zeros(len(QQ));K,M=tab([f'{k}{i:02d}' if os.path.exists(f'data/analysis/func/{k}{i:02d}.npy') else f'{k}{i}' for i in ids],l0);x=M[:,K.index('speed2 向')]
    a,b,g=abs(QQ[:,0]),QQ[:,1],abs(QQ[:,2]);n=len(x);Bt=np.random.default_rng(0).integers(0,n,(5000,n));ci=lambda f:np.nanpercentile([f(j) for j in Bt],[2.5,97.5]).round(2)
    print(lab,'線',th0,'| 蛇の回転 中央',np.median(QQ[:,2]).round(4),'負',(QQ[:,2]<0).sum(),'組の中の動き 中央',np.median(QQ[:,0]).round(4),'負',(QQ[:,0]<0).sum(),'比 中央',np.median(QQ[:,0]/QQ[:,2]).round(2),'局所 交互/蛇',np.median(b/QQ[:,3]).round(2))
    print('  向とa',S(x,a),ci(lambda j:R(x[j],a[j])),'向とb',S(x,b),ci(lambda j:R(x[j],b[j])),'bをそろえた向とa',pc(x,a,b).round(2),'向と蛇の回転c',S(x,g),'aとc',S(a,g))
