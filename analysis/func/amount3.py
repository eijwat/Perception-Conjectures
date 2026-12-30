"""二組で一番の機能を選び、残りの一組で当てる。三組をまとめた相関と、動かない見本との差(組の中で順位にし、組ごとに引き直す)。"""
s=open('analysis/func/flip12j.py').read().split("    print(lab,'線'")[0]
exec(s+'''
    globals().setdefault('G',[]).append((lab,M[:,:-1],g,a,K[:-1]))
''',globals())
KK=G[0][4];C=np.array([[R(M[:,j],g) for j in range(len(KK))] for _,M,g,a,_ in G])
for h in range(3):
    o=[i for i in range(3) if i!=h];z=np.arctanh(C[o]).mean(0);j=abs(z).argmax();_,M,g,a,_=G[h];n=len(g);b=np.random.default_rng(2).integers(0,n,(5000,n))
    print('残した組',G[h][0],'選ばれた機能',KK[j],'当たり',S(M[:,j],g),np.nanpercentile([R(M[q,j],g[q]) for q in b],[2.5,97.5]).round(2),'動かない見本',S(M[:,j],a))
rk0=lambda v:(rankdata(v)-(len(v)+1)/2)/len(v);rg=np.random.default_rng(3)
def pool(f,boot):
    X=[];Y=[];Z=[]
    for _,M,g,a,_ in G:
        q=rg.integers(0,len(g),len(g)) if boot else slice(None);X.append(rk0(M[q,KK.index(f)]));Y.append(rk0(g[q]));Z.append(rk0(a[q]))
    X,Y,Z=map(np.concatenate,(X,Y,Z));r=lambda u,v:np.corrcoef(u,v)[0,1];return r(X,Y),r(X,Z),r(X,Y)-r(X,Z)
for f in ('speed2 向','speed1 大','speed4 大','flicker 誤動'):
    p=pool(f,0);q=np.array([pool(f,1) for _ in range(3000)]);print('130個',f,'錯視の量・見本・差',np.round(p,2),*np.percentile(q,[2.5,97.5],axis=0).T.round(2))
