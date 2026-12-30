import sys;sys.argv=['x','fing'];sys.path.insert(0,'analysis/seq')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from fingj import *
L=np.array([0,.25,.75,1.])[R];pw=abs(np.fft.fft(L-L.mean(1,keepdims=True),axis=1))[:,1:4];med=lambda q:np.median(np.corrcoef(q)[tri])
print('動き1/16 の網平均と、いちばん粗い波の強さの相関',np.corrcoef(V['1/16'].mean(0),pw[:,0]**2)[0,1].round(3),'(振幅だと',np.corrcoef(V['1/16'].mean(0),pw[:,0])[0,1].round(3),')')
for nm,q in (('錯視',E),('動き1/4',V['1/4']),('動き1/16',V['1/16'])):
    U=np.concatenate([np.ones((120,1)),pw**2],1);b=np.linalg.lstsq(U,q.T,rcond=None)[0];print(nm,'似かた',med(q).round(2),'三つの波の強さを引くと',med(q-(U@b).T).round(2))
fs=sorted(glob.glob('data/analysis/seq/out/*.npz'));m=z['mir'];cc=np.where(np.arange(len(m))<m)[0];Y=[]
for p in fs: f=np.load(p);P=DD@f['P'];P=P/np.maximum(np.linalg.norm(P,axis=0),1e-9);v=(f['A']*P[0]).sum(-1);Y.append(((v-v[:,m])/2)[:,cc])
Y=np.array(Y);C=np.corrcoef(Y[:,0],Y[:,1])[:len(fs),len(fs):];print('幅1と幅2: 同じ網',np.median(np.diag(C)).round(2),'よその網',np.median(C[~np.eye(len(fs),dtype=bool)]).round(2),'自分が一番',(C.argmax(1)==np.arange(len(fs))).mean().round(2),'でたらめ',round(1/len(fs),3))
