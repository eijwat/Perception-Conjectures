"""錯視の量(4つの明るさの蛇の回転 c)と79の機能の相関を三組で。動かない見本(a)とも並べる。全体のpは並べかえ5000回の最大値。"""
s=open('analysis/func/flip12j.py').read().split("    print(lab,'線'")[0]
exec(s.replace("l0=np.zeros(len(QQ))","l0=(np.arange(50.) if k=='p' else np.array([float(np.load(f'data/analysis/same_new/S{i:04d}.npz')['loss']) for i in ids]))")+'''
    rz=lambda X:(lambda z:(z-z.mean(0))/z.std(0))(np.apply_along_axis(rankdata,0,X));X=rz(M);Y=rz(np.stack([g,a],1));C=X.T@Y/n;pm=np.random.default_rng(1);mx=np.array([abs(X.T@pm.permutation(Y[:,0])/n).max() for _ in range(5000)])
    OUT=globals().setdefault('OUT',[]);OUT.append(C);print(lab,'機能の数',len(K),'偶然の最大95%',np.quantile(mx,.95).round(2),'一番',K[abs(C[:,0]).argmax()],C[abs(C[:,0]).argmax(),0].round(2),'全体p',(mx>=abs(C[:,0]).max()).mean())
''',globals())
c=np.stack([o[:,0] for o in OUT],1);a=np.stack([o[:,1] for o in OUT],1);same=(np.sign(c)==np.sign(c[:,:1])).all(1);mn=np.where(same,abs(c).min(1),0)
print('並びの一致',np.round(spearmanr(c)[0][np.triu_indices(3,1)],2),'三組とも.31以上',int((mn>=.31).sum()),'/',len(K));print('機能 | 錯視の量 公50 前40 新40 | 動かない見本 公50 前40 新40')
for j in np.argsort(-mn): print(K[j],'|',*c[j].round(2),'|',*a[j].round(2))
