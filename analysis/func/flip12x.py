"""判定の後の探り: 機能と蛇の回転c、交互の組の中の動きa の相関の差。a の測り方の確かさ(位相どうしの一致)も見る。"""
import sys
s=open('analysis/func/flip12j.py').read().split("    print(lab,'線'")[0]
import io,contextlib;exec(s+'''
    F=np.stack([np.load(f'data/analysis/func/flip12/{k}{i:02d}.npy') for i in ids]);t=((F[:,:,0]*-cy-F[:,:,1]*cx)/np.maximum(rr,1)).reshape(n,3,3,-1)[:,:,:,M0]
    A3=(t[:,:,2]*sg[None][:,:,M0]).mean(2);C3=(t[:,:,0]-t[:,:,1]).mean(2)/2;h=t[:,:,:2];d=(h[:,:,0]-h[:,:,1])/2;loc=abs(d).mean((1,2));coh=abs(d.mean((1,2)))/loc
    rel=lambda X:np.mean([R(X[:,i],X[:,j]) for i,j in ((0,1),(0,2),(1,2))]).round(2)
    print(lab,'cの相関-aの相関',round(R(x,g)-R(x,a),2),ci(lambda j:R(x[j],g[j])-R(x[j],a[j])),'aをそろえた向とc',pc(x,g,a).round(2),'cをそろえた向とa',pc(x,a,g).round(2),'| 位相どうしの一致 a',rel(A3),'c',rel(C3),'| 蛇の局所の大きさと向',R(x,loc).round(2),'蛇のそろいと向',R(x,coh).round(2),'| cと前のW',R(g,y).round(2) if lab=='前40' else '')
''',globals())
