"""「向きの正しさ」を分ける: むらのなさ(正解を使わない)、各点の角度だけ、画面平均の向き。"""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('analysis/func/judge.py').read())
S=lambda a,b:round(float(spearmanr(a,b)[0]),2);k=N.index('speed2')
for lab,q,y in (('増40',[f'n{i}' for i in ids],abs(WW[:,0])),('公50',[f'p{i}' for i in range(50)],abs(np.array(wp)))):
    F=np.stack([np.load(f'data/analysis/func/{x}.npy')[k] for x in q]).astype(float);z=F[:,:,0]-1j*F[:,:,1];t=(U[k]+1j*V[k])[None];t=t/abs(t)
    full=((z*t.conj()).real.sum(2)/np.sqrt((abs(z)**2).sum(2)*z.shape[2])).mean(1)
    even=(abs(z.mean(2))/np.sqrt((abs(z)**2).mean(2))).mean(1);mag=(abs(z).mean(2)/np.sqrt((abs(z)**2).mean(2))).mean(1)
    ang=((z*t.conj()).real/np.maximum(abs(z),1e-9)).mean((1,2));mean=np.cos(np.angle(z.mean(2)*t[:,:,0].conj())).mean(1)
    print(lab,'元の数',S(full,y),'| むらのなさ',S(even,y),'大きさのそろい',S(mag,y),'各点の角度',S(ang,y),'画面平均の向き',S(mean,y),'中央値',np.median(mean).round(3),'| 元とむら',S(full,even))
