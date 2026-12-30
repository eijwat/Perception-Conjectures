"""変えた図での関係を三組で。"""
import sys;sys.path.insert(0,'analysis/pairs')
from measure import *;from scipy.stats import spearmanr
L2=[str(x).split('|') for x in np.load('data/analysis/pairs/stim2.npz')['label']];W=slice(2,8);R=lambda a,b:spearmanr(a,b)[0]
def two(q):
    F=np.load(f'data/analysis/pairs/s2/{q}.npy').astype(float);vx,vy=F[:,:,0],-F[:,:,1];o={};ix=lambda a,b,c_:[i for i,l in enumerate(L2) if l==[a,b,str(c_)]][0];al=r<170
    for n in ('周40','周78','速2','速8','薄'):
        v=[]
        for a in (45,135,225,315):
            an={}
            for w,wx,wy in (('横',312,78),('縦',78,312)): q_=(abs(cx)<wx/2)&(abs(cy)<wy/2);i=ix('barber'+n,w,a);an[w]=dg(np.arctan2(vy[i,W][:,q_].mean()*np.sign(np.sin(np.radians(a))),vx[i,W][:,q_].mean()*np.sign(np.cos(np.radians(a)))))
            v.append((an['縦']-an['横'])/2)
        o['看柱 '+n]=np.mean(v)
    dev=lambda i,a,s:s*dg(np.arctan2(-vx[i,W][:,al].mean()*np.sin(a)+vy[i,W][:,al].mean()*np.cos(a),vx[i,W][:,al].mean()*np.cos(a)+vy[i,W][:,al].mean()*np.sin(a)))
    for n in ('周78','角10-45','角30-65','速2','薄'): o['重ね縞 '+n]=np.mean([dev(ix('plaid'+n,str(s),a),np.radians(a),s) for a in (0,90,180,270) for s in (1,-1)])
    # 線の向きは a+90+s*45、法線は a+s*45 なので、正 = 法線の側へのずれ
    for n in ('40','60'): o['線 '+n]=np.mean([dev(ix('line'+n,str(s),a),np.radians(a),s) for a in (0,90,180,270) for s in (1,-1)])
    pj=lambda i,a,q_:(vx[i,W][:,q_]*np.cos(np.radians(a))+vy[i,W][:,q_]*np.sin(np.radians(a))).mean();S=(r>85)&(r<165)
    for n,rad,st in (('半30',20,'半30'),('半70',58,'半70'),('速2',38,'半50'),('速8',38,'半50'),('灰',38,'灰')): o['引きこみ '+n]=np.mean([(pj(ix('induce'+n,'動',a),a,r<rad)-pj(ix('induce'+st,'止',a),a,r<rad))/pj(ix('induce'+n,'動',a),a,S) for a in range(10,370,60)])
    return o
G={'公50':[f'p{i:02d}' for i in range(50)],'前40':[f'n{i:02d}' for i in list(range(4,24))+list(range(44,64))],'新40':[f'n{i:02d}' for i in list(range(24,40))+list(range(64,88))]};D={}
for k,g in G.items():
    n,V,h,_=M(g);v={a:V[:,j] for j,a in enumerate(n)};v['引きこみ']=-v['誘導'];t=[two(q) for q in g];v.update({a:np.array([x[a] for x in t]) for a in t[0]});v['向き']=np.array([col(q,'speed2 向') for q in g]);D[k]=v
f=lambda a,b:' / '.join(f'{R(D[k][a],D[k][b]):5.2f}' for k in G);K=list(t[0])
print('中央と四分位(公50)');[print('  ',a,np.quantile(D['公50'][a],[.25,.5,.75]).round(2),'正',(np.concatenate([D[k][a] for k in G])>0).mean().round(2)) for a in K]
print('重ね縞(もと) ×');[print('  ',a,f(a,'重ね縞')) for a in K if a[0]=='看']
print('看柱(もと) ×');[print('  ',a,f(a,'看柱')) for a in K if a[0] in '重線看']
print('重ね縞(もと) × 線、重ね縞');[print('  ',a,f(a,'重ね縞')) for a in K if a[0] in '重線']
print('蛇 ×');[print('  ',a,f(a,'蛇')) for a in K if a[0] in '引線看重'];print('向き ×');[print('  ',a,f(a,'向き')) for a in ['看柱','重ね縞','引きこみ']+K if a[0] in '引線看重']
