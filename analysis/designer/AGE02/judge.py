"""AGE02 の判定。引数: フォルダー名(run) 網の番号の範囲 はじめ 終わり [blind](blind なら S を開かず、A1 と A2 の差のばらつきだけ)
測定(measure.py)の結果だけを読む。各条件の最後の3区切りを平均する。D_x = (S の x − A1・A2 の平均の x)・符号 ÷ |出発点の x|"""
import sys,glob,os,numpy as np;sys.path.insert(0,'analysis/designer/AGE02')
from scipy.stats import spearmanr
from human import table
RUN,lo,hi=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);BL='blind' in sys.argv;h=table(list(range(10,21))).mean(axis=1).values
c=np.load('data/analysis/same1/rc.npy');cy,cx=c.T;rr=np.hypot(cx,cy);m=(rr>=.35*rr.max())&(rr<=.98*rr.max());th=np.degrees(np.arctan2(cy,cx))%360;sg=np.stack([1-2*((((th-p*60)%360)//30).astype(int)%2) for p in (0,1/3,2/3)])
def q(f):
    z=np.load(f);t=((z['flip'][1][:,:,0]*-cy-z['flip'][1][:,:,1]*cx)/np.maximum(rr,1));e=z['speed2'].astype(float);w=e[:,0]-1j*e[:,1]
    return dict(蛇=(t[:,0]-t[:,1])[:,m].mean()/2,組の中=(t[:,2]*sg)[:,m].mean(),局所=abs(t[:,2][:,m]).mean(),人の型=z['map']@h/(h@h),型の相関=spearmanr(z['map'],h)[0],W=float(z['W']),回転=float(z['rot']),模様=float(z['gain']),むらのなさ=(abs(w.mean(1))/np.sqrt((abs(w)**2).mean(1))).mean(),遅い誤差=float(z['e_slow']) if 'e_slow' in z.files else np.nan,**{k:float(z[k]) for k in ('slow0.03','slow0.01','slow0.003','con0.1','con0.03','con0.01')})
def avg(i,cnd):
    f=sorted(glob.glob(f'data/analysis/age02/{RUN}/{i:03d}_{cnd}_*.pt.m.npz'),key=lambda x:int(x.split('_')[-1][:-9]))[-3:]
    if len(f)<3: return None
    L=[q(x) for x in f];return {k:float(np.mean([y[k] for y in L])) for k in L[0]}
MAIN='蛇';CTRL=['組の中','局所','遅い対照','薄い対照','回転'];rows=[]
for i in range(lo,hi):
    b=q(f'data/analysis/age02/base/{i:03d}.npz');a1,a2=avg(i,'A1'),avg(i,'A2')
    if a1 is None or a2 is None or abs(b[MAIN])<.005: print('外した網',i,'測定の数か、出発点の蛇の大きさ',round(b[MAIN],4));continue
    pick=lambda p:min((k for k in b if k.startswith(p)),key=lambda k:abs(np.log(abs(b[k])/abs(b[MAIN]))));al={'遅い対照':pick('slow'),'薄い対照':pick('con')};g=lambda d,x:d[al.get(x,x)];rows.append((i,b,a1,a2,None if BL else {k:avg(i,k) for k in ('S','T','C','A1x','A2x','R')},g))
n=len(rows);print('網',n);B=np.random.default_rng(0).integers(0,n,(20000,n));ci=lambda v,p=95:np.percentile(np.median(np.asarray(v)[B],1),[50-p/2,50+p/2]);X=[MAIN]+CTRL+['人の型','W','模様']
def D(s,t,x,b,g): return (g(s,x)-t(x))*np.sign(g(b,x))/abs(g(b,x))
dd={x:np.array([D(r[2],lambda y:r[5](r[3],y),x,r[1],r[5]) for r in rows]) for x in X};print('■ひとりでにゆれる幅 A1−A2: 1.48×中央絶対偏差',{x:round(1.48*float(np.median(abs(dd[x]))),3) for x in X})
print('A の平均 ÷ 出発点 (中央)',{x:round(float(np.median([(r[5](r[2],x)+r[5](r[3],x))/2/r[5](r[1],x) for r in rows])),2) for x in X})
s=.87*1.48*np.median(abs(dd[MAIN]));print('主の比べのゆれの見積もり s =',round(float(s),3),'→',('この数の網で進む' if s<=.35 else '40網へ増やす' if s<=.5 else 'やめる'))
if BL: sys.exit()
def verdict(cnd,ref=('A1','A2'),p=95):
    R=[r for r in rows if r[4][cnd] is not None and all(({'A1':r[2],'A2':r[3]}.get(k) or r[4].get(k)) for k in ref)]
    if len(R)<15: return print(f'■{cnd}: 網 {len(R)} → 決められない')
    global B;B=np.random.default_rng(0).integers(0,len(R),(20000,len(R)));T=lambda r,y:np.mean([r[5]({'A1':r[2],'A2':r[3]}.get(k) or r[4][k],y) for k in ref])
    d={x:np.array([D(r[4][cnd],lambda y:T(r,y),x,r[1],r[5]) for r in R]) for x in X};w=d[MAIN];M,(l,u)=np.median(w),ci(w,p);print(f'■{cnd} 対 {ref}: 網 {len(R)}');[print('  D',x,np.median(d[x]).round(3),ci(d[x],p).round(3)) for x in X]
    if u<0 and M<=-.2: a='落ちた'
    elif l>0 and M>=.2: a='強まった'
    elif l>-.2 and u<.2: a='変わらない'
    else: a='決められない'
    print('  第1段:',a)
    if a=='落ちた':
        sp=[];no=[]
        for x in CTRL:
            e=w-d[x];l,u=ci(e,p);print('   蛇−',x,np.median(e).round(3),(l.round(3),u.round(3)));sp.append(u<0 and np.median(e)<=-.2);no.append(l>-.2)
        print('  第2段:','蛇の並びへの回転の答えに特有の低下' if all(sp) else '特有ではない: '+'、'.join(x for x,k in zip(CTRL,no) if k)+' も同じか、それ以上に落ちた' if any(no) else '落ちたが、特有かは決められない')
    return d,R
k=np.array([r[4]['S']['遅い誤差']<(r[2]['遅い誤差']+r[3]['遅い誤差'])/2 for r in rows if r[4]['S']]);print('■前提 遅い映像の誤差が A より小さい網',k.sum(),'/',len(k),'→','満たす' if len(k)>=15 and k.mean()>=.8 else '満たさない。S の判定はすべて「決められない」と読む')
o=verdict('S')
if o:
    d,R=o;ev=np.array([(r[4]['S']['むらのなさ']-(r[2]['むらのなさ']+r[3]['むらのなさ'])/2) for r in R]);e2=np.array([r[2]['むらのなさ']-r[3]['むらのなさ'] for r in rows]);r1=spearmanr(ev,d[MAIN])[0];r2=spearmanr(e2,dd[MAIN])[0];z=np.tanh((np.arctanh(r1)+np.arctanh(r2))/2)
    print('■副(むらのなさの変化と蛇の変化) S−A',round(r1,2),'A1−A2',round(r2,2),'まとめ',round(float(z),2),'→','対応する' if z>=.31 else '対応しない' if z<=0 else '決められない')
    for c2 in ('T','C'): verdict(c2,p=99)
    k=verdict('R',('A1x','A2x'))
    if k:
        dr,R2=k;ids=[r[0] for r in R];w0=np.array([d[MAIN][ids.index(r[0])] for r in R2]);l,u=ci(dr[MAIN]);l2,u2=ci(dr[MAIN]-w0);sgn=np.sign(np.median(w0));print('■戻るか: 戻した後の D',np.median(dr[MAIN]).round(3),(l,u),'→','戻った' if l>-.2 and u<.2 and (l2>0 if sgn<0 else u2<0) else '戻らない' if l2>-.2 and u2<.2 and not l<0<u else '決められない')
