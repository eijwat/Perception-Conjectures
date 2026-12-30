import sys,glob,os;sys.path.insert(0,'analysis/pairs')
from measure import *;from scipy.stats import binomtest
L=[str(x).split('|') for x in np.load('data/analysis/silence/stim2.npz')['label']];C=['もと','Tm20','Tm5c','Tm5b','Tm5a','4つ全部','Tm16','TmY14','Tm28'];ix=lambda *k:[i for i,l in enumerate(L) if all(a is None or a==b for a,b in zip(k,l))]
def val(f):
    f=f.astype(float);vx,vy=f[:,:,0],-f[:,:,1];o={}          # 図,6(コマ10〜39),721
    num=[];den=[]
    for lv in ('0.15','0.85'):
        for s in (1,-1):
            t=lambda i:np.array([s*vx[i,b-2][(abs(cy)<45)&(abs(cx-s*(4*(5*b+2)-100))<65)].mean() for b in range(2,8)])
            a,b=ix('foot','縞'+lv,str(s));u=ix('foot','灰'+lv,str(s))[0];num.append(np.sqrt((((t(a)-t(b))/2)**2).mean()));den.append(abs(t(u).mean()))
    o['足踏み']=np.mean(np.array(num)/den);o['足 ゆれ']=np.mean(num);o['足 灰色の速さ']=np.mean(den)
    k=ix('disk');g=f[k].mean(1).reshape(3,3,2,-1);M0=(r>=.35*r.max())&(r<=.98*r.max());t=((-cy*g[:,:,0]-cx*g[:,:,1])/np.maximum(r,1))[:,:,M0].mean(2);o['蛇']=(-(t[:,0]-t[:,1])/2).mean()
    pj=lambda i,a,q:(vx[i][:,q]*np.cos(np.radians(a))+vy[i][:,q]*np.sin(np.radians(a))).mean();al=r<170;o['基本波ぬき']=np.mean([-pj(i,int(L[i][2]),al)/pj(ix('mf','あり',L[i][2])[0],int(L[i][2]),al) for i in ix('mf','ぬき')])
    for n in ('speed2','speed4','con0.2'):
        h=f[ix(n)][:,:4].mean(1);a=np.radians(np.arange(6)*60+10)[:,None];x,y=h[:,0],-h[:,1];d=x*np.cos(a)+y*np.sin(a);o[n+' 大']=d.mean();o[n+' 向']=(d.sum(1)/np.sqrt((x**2+y**2).sum(1)*721)).mean()
    o['薄い/濃い']=o['con0.2 大']/o['speed4 大'];return o
fs=sorted(glob.glob('data/analysis/silence/sil2/*.npy'));V=[];N=[os.path.basename(p)[:-4] for p in fs]
for p in fs: R=[val(x) for x in np.load(p)];V.append([list(q.values()) for q in R])
V=np.array(V);K=list(R[0]);G=np.array(['公開' if n[0]=='p' else '新40' if int(n[1:]) in range(24,40) or int(n[1:])>=64 else '前40' for n in N]);print('網',len(N),{g:int((G==g).sum()) for g in set(G)},'もとの中央',dict(zip(K,np.median(V[:,0],0).round(3).tolist())))
np.savez('data/analysis/silence/val2.npz',V=V,K=K,N=N,C=C)
for c_ in range(1,9):
    print('■',C[c_]);Q=V[:,c_]/V[:,0]
    for k in ('足踏み','足 ゆれ','足 灰色の速さ','蛇','基本波ぬき','speed2 大','speed4 大','speed4 向','薄い/濃い'):
        j=K.index(k);u=V[:,c_,j]>V[:,0,j];print(f'   {k:9s} 比の中央 {np.median(Q[:,j]):.3f} 増えた網 {u.mean():.2f} (p {binomtest(int(u.sum()),len(u)).pvalue:.1e})',*[f'{g} {np.median(Q[G==g,j]):.2f}/{u[G==g].mean():.2f}' for g in ('公開','前40','新40')])
