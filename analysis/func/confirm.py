"""固定した確かめ。引数 old なら前の40個で動作だけ確かめる。"""
import io,contextlib,sys
old='old' in sys.argv
with contextlib.redirect_stdout(io.StringIO()): exec(open('analysis/func/judge.py').read())
if not old: ids=list(range(24,40))+list(range(64,88))
Z=[np.load(f'data/analysis/same_new/S{i:04d}.npz') for i in ids];A=np.stack([z['A'] for z in Z]).astype(float);Wn=(A[:,:,1]-A[:,:,0])/2;l=np.array([float(z['loss']) for z in Z]);y=abs(Wn[:,0]);sh=abs(Wn[:,1:]);n=len(ids)
S=lambda a,b:tuple(np.round([float(v) for v in spearmanr(a,b)],4))
K,M=tab([f'n{i}' for i in ids],l);x=M[:,K.index('speed2 向')];B=np.random.default_rng(0).integers(0,n,(10000,n));ci=lambda f:np.nanpercentile([f(b) for b in B],[2.5,97.5]).round(2);R=lambda a,b:spearmanr(a,b)[0]
print('網',n,'正の W',(Wn[:,0]>0).sum(),'|W|中央値',np.median(y).round(4),'でたらめ',np.median(sh).round(4),'誤差の幅',l.min().round(1),np.median(l).round(1),l.max().round(1))
print('■主 速さ2の向 と |W|',S(x,y),ci(lambda b:R(x[b],y[b])))
o=np.argsort(l);print('副2 よい20個',S(x[o[:n//2]],y[o[:n//2]]),'誤差をそろえて',part(x[:,None],y,l).round(2))
s10=sh[:,:10].mean(1);print('副3 でたらめ10枚平均と',S(x,s10),'差の幅',ci(lambda b:R(x[b],y[b])-R(x[b],s10[b])))
F=np.stack([np.load(f'data/analysis/func/n{i}.npy')[N.index('speed2')] for i in ids]).astype(float);z=F[:,:,0]-1j*F[:,:,1];q0=N.index('speed2');t=(U[q0]+1j*V[q0])[None];t=t/abs(t);rms=np.sqrt((abs(z)**2).mean(2))
even=(abs(z.mean(2))/rms).mean(1);mag=(abs(z).mean(2)/rms).mean(1);ang=((z*t.conj()).real/np.maximum(abs(z),1e-9)).mean((1,2));me=np.cos(np.angle(z.mean(2)*t[:,:,0].conj())).mean(1)
print('副4 むらのなさ',S(even,y),'大きさのそろい',S(mag,y),'各点の角度',S(ang,y),'画面平均の向き',S(me,y))
c=np.array([R(x,sh[:,j]) for j in range(sh.shape[1])]);print('副5 1枚ごと',np.sort(c)[::-1].round(2),'並んだ円盤の順位',1+(c>=R(x,y)).sum(),'/',1+len(c))
if 'flow' in Z[0]:
    f=np.stack([zz['flow'][:4] for zz in Z]).astype(float);tg=((f[:,:,0]*(-dy)-f[:,:,1]*dx)/np.maximum(np.hypot(dx,dy),1))[:,:,mm];d=((tg[:,2]-tg[:,3])-(tg[:,0]-tg[:,1]))/4;loc=abs(d).mean(1);coh=abs(d.mean(1))/loc
    print('副6 局所の大きさ',S(x,loc),'輪でのそろい',S(x,coh),'そろえた相関',part(x[:,None],y,loc).round(2),part(x[:,None],y,coh).round(2),'検算',abs(abs(d.mean(1))-y).max())
print('参考 誤差と W',S(l,Wn[:,0]),'むらのなさとの一番強い機能',[(K[j],round(float(v),2)) for v,j in sorted(((R(M[:,j],y),j) for j in range(len(K))),key=lambda a:-abs(a[0]))[:5]])
if not old:
    L8=np.r_[L,l];W8=np.r_[WW[:,0],Wn[:,0]];g=np.argsort(L8)[:40];print('■計画3 80個のよい40個 誤差とW',S(L8[g],W8[g]),'80個全体(参考)',S(L8,W8),'よい40個で 向 と |W|(参考)',S(np.r_[tab([f'n{i}' for i in list(range(4,24))+list(range(44,64))],L)[1][:,K.index('speed2 向')],x)[g],abs(W8[g])))
