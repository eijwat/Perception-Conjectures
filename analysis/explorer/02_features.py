"""画像ごとの解釈できる特徴量。引数: shard nshard (既定は全部を4プロセスで)"""
from common import *
from scipy import ndimage as nd
from multiprocessing import Pool
import warnings; warnings.filterwarnings('ignore')
m,X,S=cache()
M_=np.array([[.4124564,.3575761,.1804375],[.2126729,.7151522,.0721750],[.0193339,.1191920,.9503041]],np.float32)
def lab(u8):
    xyz=s2l(u8)@M_.T; Y=xyz[...,1]; t=xyz/np.array([.95047,1,1.08883],np.float32)
    f=np.where(t>0.008856,np.cbrt(t),7.787*t+16/116)
    return Y,116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])
def trim(L,a,b):
    e=np.concatenate([np.c_[L[0],a[0],b[0]],np.c_[L[-1],a[-1],b[-1]],np.c_[L[:,0],a[:,0],b[:,0]],np.c_[L[:,-1],a[:,-1],b[:,-1]]])
    md=np.median(e,0); same=(np.abs(e-md).max(1)<4).mean()
    if same<.6: return 0,L.shape[0],0,L.shape[1],same
    d=(np.maximum(np.maximum(abs(L-md[0]),abs(a-md[1])),abs(b-md[2]))>6)
    ys=np.where(d.sum(1)>1)[0]; xs=np.where(d.sum(0)>1)[0]
    if len(ys)<40 or len(xs)<40: return 0,L.shape[0],0,L.shape[1],same
    return ys[0],ys[-1]+1,xs[0],xs[-1]+1,same
def scr(L,rng):
    n=rng.rand(*L.shape); P=np.angle(np.fft.rfft2(n)); F=np.fft.rfft2(L-L.mean())
    return np.fft.irfft2(np.abs(F)*np.exp(1j*P),s=L.shape)+L.mean()
def gr(L,s): return nd.gaussian_filter(L,s,order=(0,1)),nd.gaussian_filter(L,s,order=(1,0))
def sk(d):
    v=(d*d).mean(); return float((d**3).mean()/v**1.5) if v>1e-9 else np.nan
def ori(L,s,i):
    gx,gy=gr(L,s); A=nd.gaussian_filter(gx*gx,i);B=nd.gaussian_filter(gy*gy,i);C=nd.gaussian_filter(gx*gy,i)
    th=.5*np.arctan2(2*C,A-B); co=np.sqrt((A-B)**2+4*C*C); return th,co,A+B   # 勾配の向き
def asym(L,o,pre):
    """段差の非対称(のこぎり度)と尺度間の勾配の向きの食い違い"""
    g1x,g1y=gr(L,1.0); H,W=L.shape
    y,x=np.mgrid[:H,:W]; y=y-(H-1)/2; x=x-(W-1)/2; r=np.hypot(x,y); ok=(r>.15*min(H,W)/2)&(r<=min(H,W)/2)
    gt=(-y*g1x+x*g1y)/np.maximum(r,1); g_r=(x*g1x+y*g1y)/np.maximum(r,1)   # gt>0: 時計回りに進むと明るくなる(yは下向き)
    o[pre+'sk_ang']=sk(gt[ok]); o[pre+'sk_rad']=sk(g_r[ok]); o[pre+'sk_x']=sk(g1x); o[pre+'sk_y']=sk(g1y)
    T=48; vals=[];ws=[]
    for i in range(0,H-T+1,T):
        for j in range(0,W-T+1,T):
            a=g1x[i:i+T,j:j+T];b=g1y[i:i+T,j:j+T]; e=(a*a+b*b).mean()
            if e<.05: continue
            t=.5*np.arctan2(2*(a*b).mean(),(a*a-b*b).mean()); vals.append(abs(sk(a*np.cos(t)+b*np.sin(t)))); ws.append(1)
    o[pre+'sk_loc']=float(np.mean(vals)) if vals else np.nan
    for s in(4,10):
        gx,gy=gr(L,s); d=g1x*gx+g1y*gy; o[pre+f'opp{s}']=float(-np.minimum(d,0).sum()/(np.abs(d).sum()+1e-9))
def feat(i):
    H,W=S[i]; o=dict(i=i,H0=H,W0=W)
    if min(H,W)<100: return o
    Y,L,a,b=[z.astype(np.float32) for z in lab(np.array(X[i,:H,:W]))]
    y0,y1,x0,x1,same=trim(L,a,b); o['bg_uniform']=float(same)
    bd=np.r_[L[0],L[-1],L[:,0],L[:,-1]]; o['bgL']=float(np.median(bd)) if same>=.6 else np.nan
    Y,L,a,b=[z[y0:y1,x0:x1] for z in(Y,L,a,b)]; H,W=L.shape; o['H']=H;o['W']=W
    if min(H,W)<80: return o
    # A 明るさ
    o['Lmean']=L.mean();o['Lsd']=L.std();o['Lskew']=float(((L-L.mean())**3).mean()/(L.std()+1e-6)**3);o['Yskew']=float(((Y-Y.mean())**3).mean()/(Y.std()+1e-6)**3)
    o['f_blk']=(L<15).mean();o['f_wht']=(L>93).mean();o['f_mid']=((L>40)&(L<65)).mean()
    hL=np.bincount(np.clip((L/4).astype(int),0,24).ravel(),minlength=25)/L.size
    pk=[k for k in range(25) if hL[k]>.03 and hL[k]>=max(hL[max(k-1,0)],hL[min(k+1,24)])]; o['nlev']=len(pk); o['toplev3']=float(np.sort(hL)[-3:].sum())
    q=(np.clip((L/10).astype(int),0,9)*400+np.clip(((a+100)/10).astype(int),0,19)*20+np.clip(((b+100)/10).astype(int),0,19)).ravel()
    pq=np.bincount(q,minlength=4000)/q.size; pq=pq[pq>0]; o['ncol_eff']=float(np.exp(-(pq*np.log(pq)).sum()))
    # B 色
    c=np.hypot(a,b); o['chroma']=c.mean(); 
    if c.mean()>4:
        cc=lambda u,v: float(np.corrcoef(u.ravel(),v.ravel())[0,1])
        o['rLa']=cc(L,a);o['rLb']=cc(L,b);o['rab']=cc(a,b); hue=np.arctan2(b,a); z=(c*np.exp(1j*hue)).sum()/c.sum(); z2=(c*np.exp(2j*hue)).sum()/c.sum()
        o['hue1']=abs(z);o['hue2']=abs(z2);o['hue2ax']=float(np.degrees(np.angle(z2))/2)
        hh=np.histogram(hue,bins=12,range=(-np.pi,np.pi),weights=c)[0]/c.sum()
        for k in range(12): o[f'h{k}']=float(hh[k])
        gL=np.hypot(*gr(L,1));gC=np.hypot(np.hypot(*gr(a,1)),np.hypot(*gr(b,1))); w=np.hypot(gL,gC); e=w>np.percentile(w,90); o['equil']=float((gC[e]>4*gL[e]).mean())
        # 色と明るさの位相: 色の勾配と明るさの勾配の向き
        for nm,u in(('a',a),('b',b)):
            ux,uy=gr(u,1);lx,ly=gr(L,1);d=ux*lx+uy*ly;o['gcos_L'+nm]=float(d.sum()/(np.sqrt((ux**2+uy**2).sum()*(lx**2+ly**2).sum())+1e-9))
    # C スペクトル
    n=min(H,W); l=L[(H-n)//2:(H-n)//2+n,(W-n)//2:(W-n)//2+n]; w=np.hanning(n); P=np.abs(np.fft.fftshift(np.fft.fft2((l-l.mean())*np.outer(w,w))))**2
    fy,fx=np.mgrid[:n,:n]-n//2; R=np.hypot(fx,fy); T=np.degrees(np.arctan2(fy,fx))%180; ri=R.astype(int).ravel(); pr=np.bincount(ri,P.ravel())/np.maximum(np.bincount(ri),1)
    f=np.arange(3,n//2-2); lf,lp=np.log10(f),np.log10(pr[f]+1e-9); 
    fb=np.geomspace(3,n//2-2,16); bi=np.digitize(f,fb); xb=np.array([lf[bi==k].mean() for k in range(1,17) if (bi==k).any()]); yb=np.array([lp[bi==k].mean() for k in range(1,17) if (bi==k).any()])
    A=np.polyfit(xb,yb,1); res=yb-np.polyval(A,xb); o['slope']=A[0]; o['specpk']=res.max(); o['specpk_f']=10**xb[res.argmax()]
    bnd=(R>=5)&(R<n//2); W_=P*R*R*bnd; tot=W_.sum()+1e-9   # f^2 で白色化
    card=lambda c0,wd:float(W_[(np.minimum(abs(T-c0),180-abs(T-c0))<=wd)].sum()/tot)
    o['pw_vert']=card(0,10);o['pw_horz']=card(90,10);o['pw_d45']=card(45,10);o['pw_d135']=card(135,10)
    th=np.histogram(T[bnd],36,(0,180),weights=W_[bnd])[0]/tot
    for k in range(36): o[f'o{k}']=float(th[k])
    o['ori_ent']=float(-(th[th>0]*np.log(th[th>0])).sum()/np.log(36))
    # D,E 非対称  (本物・位相かき混ぜ)
    asym(L,o,''); asym(scr(L,np.random.RandomState(i)),o,'S_')
    # F 局所と大域の向きの差
    for s2,i2 in((5,10),):
        t1,c1,_=ori(L,1.0,4);t2,c2,_=ori(L,s2,i2); d=(np.degrees(t1-t2)+90)%180-90; wt=np.sqrt(c1*c2); 
        hd=np.histogram(d,36,(-90,90),weights=wt)[0]/(wt.sum()+1e-9)
        for k in range(36): o[f'd{k}']=float(hd[k])
        sg=np.sin(np.radians(2*d)); o['chir']=float((wt*sg).sum()/((wt*abs(sg)).sum()+1e-9))
    # G 対称
    from PIL import Image
    z=np.asarray(Image.fromarray(nd.gaussian_filter(L,max(H,W)/128)).resize((64,64),Image.BILINEAR)); z=z-z.mean(); v=(z*z).mean()+1e-6
    for nm,t in(('LR',z[:,::-1]),('UD',z[::-1]),('R180',z[::-1,::-1]),('R90',np.rot90(z))): o['sym_'+nm]=float((z*t).mean()/v)
    zz=z[:, :32]-z[:, :32].mean(); z3=z[:,32:]-z[:,32:].mean(); den=np.sqrt((zz**2).mean()*(z3**2).mean())+1e-6
    o['half_tr']=float((zz*z3).mean()/den); o['half_mi']=float((zz*z3[:,::-1]).mean()/den)
    # H くり返し
    def acp(F):
        ac=np.fft.fftshift(np.fft.irfft2(np.abs(np.fft.rfft2(F-F.mean()))**2,s=F.shape)); return ac/ac.max()
    ac=acp(nd.gaussian_filter(L,1)-nd.gaussian_filter(L,30)); cy,cx=H//2,W//2; mx=(nd.maximum_filter(ac,7)==ac); rr=np.hypot(*(np.mgrid[:H,:W]-np.array([cy,cx])[:,None,None])); mk=mx&(rr>8)&(rr<n*.45)
    if mk.any(): j=np.argmax(np.where(mk,ac,-9)); o['ac_pk']=float(ac.ravel()[j]); o['ac_per']=float(rr.ravel()[j]); o['ac_n']=n/o['ac_per']
    # 極座標: 角方向の周期
    ph=np.linspace(0,2*np.pi,512,endpoint=False); rs=np.linspace(.2,.95,40)*n/2; cyy=(H-1)/2;cxx=(W-1)/2
    pol=nd.map_coordinates(L,[cyy+rs[:,None]*np.sin(ph),cxx+rs[:,None]*np.cos(ph)],order=1); Fp=np.abs(np.fft.rfft(pol-pol.mean(1,keepdims=True),axis=1))**2; ps=Fp.sum(0)/(Fp.sum()+1e-9); o['ang_m']=int(ps[1:129].argmax()+1); o['ang_share']=float(ps[1:129].max())
    # I 光の向き
    yy,xx=np.mgrid[:H,:W]; o['rLy']=float(np.corrcoef(L.ravel(),yy.ravel())[0,1]);o['rLx']=float(np.corrcoef(L.ravel(),xx.ravel())[0,1])
    # J 輪郭の曲がり: 符号つき等高線曲率(正=明るい側が凸に囲まれる)
    s=2; Lx,Ly=gr(L,s);Lxx=nd.gaussian_filter(L,s,order=(0,2));Lyy=nd.gaussian_filter(L,s,order=(2,0));Lxy=nd.gaussian_filter(L,s,order=(1,1)); g2=Lx**2+Ly**2; k=-(Lxx*Ly**2-2*Lxy*Lx*Ly+Lyy*Lx**2)/(g2**1.5+1e-3); w=np.sqrt(g2); e=w>max(np.percentile(w,85),.3)
    if e.sum()>50: kk=np.clip(k[e],-.5,.5); o['curv_abs']=float(np.median(abs(kk))*n); o['curv_sgn']=float(np.mean(np.sign(kk)*(abs(kk)>2/n)))
    g=np.hypot(*gr(L,1)); o['edge_kurt']=float((g**4).mean()/((g**2).mean()**2+1e-9)); o['edge_dens']=float((g>3).mean())
    return o
if __name__=='__main__':
    import sys; os.nice(10)
    sh=int(sys.argv[1]);ns=int(sys.argv[2]); out=OUT+f'feat_{sh:02d}.csv'
    idx=range(sh,len(m),ns)
    with Pool(4) as P: R=P.map(feat,idx,chunksize=20)
    pd.DataFrame(R).to_csv(out,index=False); print(sh,len(R))
