import io,contextlib,sys
sys.argv=['x'];
with contextlib.redirect_stdout(io.StringIO()): exec(open('analysis/func/confirm.py').read())
from scipy.stats import rankdata
def go(lab,ids):
    Z=[np.load(f'data/analysis/same_new/S{i:04d}.npz') for i in ids];A=np.stack([z['A'] for z in Z]).astype(float);w=(A[:,:,1]-A[:,:,0])/2;a=abs(w);l=np.array([float(z['loss']) for z in Z])
    K,M=tab([f'n{i}' for i in ids],l);x=M[:,K.index('speed2 向')];r=a[:,1:].mean(1);med=np.median(a,0)
    rx,ry,rr=map(rankdata,(x,a[:,0],r));p=lambda u,v,c:np.corrcoef(u-np.polyval(np.polyfit(c,u,1),c),v-np.polyval(np.polyfit(c,v,1),c))[0,1]
    print(lab,'円盤数',a.shape[1],'蛇の|W|中央値',med[0].round(4),'でたらめ中央値の幅',np.quantile(med[1:],[0,.5,1]).round(4),'蛇の順位',1+(med[1:]>=med[0]).sum(),'向きのそろい 蛇',max((w[:,0]>0).mean(),(w[:,0]<0).mean()),'でたらめ',np.sort([max((v>0).mean(),(v<0).mean()) for v in w[:,1:].T])[::-1].round(2))
    print('  蛇とでたらめ平均の相関',R(a[:,0],r).round(2),'向とでたらめ平均',R(x,r).round(2),'でたらめをそろえた 向と蛇',p(rx,ry,rr).round(2),'蛇をそろえた 向とでたらめ',p(rx,rr,ry).round(2))
go('前40',list(range(4,24))+list(range(44,64)));go('新40',list(range(24,40))+list(range(64,88)))
