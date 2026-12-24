import sys; S='/tmp/claude-1000/s/935508698358/scratchpad/explorer/'; sys.path.insert(0,S); from ras import *; from rd import rd
w=lambda d:(d+90)%180-90
D='data/gaze/ori/'; sets={}
for e in('01','02','03'):
    a=rd(D+f'5158542_SD_RM_Exp{e}_dataset.csv'); print(e,list(a),len(a['obs'])); 
    if 'resp' not in a: a['resp']=(a['theta']+a['error'])%180
    sets['RM'+e]=(a['obs'],a['theta'],a['resp']%180)
a=rd(D+'12699374_SD and SZ-dataset-zenodo.csv'); sets['SZ']=(a['obs'],a['theta'],a['resp']%180); print(len(a['obs']),np.unique(a['obs']).size)
L=[]
rng=np.random.RandomState(0)
for n,(o,t,r) in sets.items():
    e=w(r-t); big=np.abs(e)>35; print(n,'大きな誤り',big.sum(),'/',np.isfinite(e).sum())
    L.append((n+' resp vs theta |e|>35',t[big]+rng.uniform(-1,1,big.sum()),r[big],(0,180),(0,180)))
    for lab,ref in(('mirror V',-t),('90-t',90-t),('t+90',t+90)):
        d=w(r-ref)[big]; h=np.histogram(d,np.arange(-90,91,15))[0]; print('  ',lab,h)
    same=np.r_[False,o[1:]==o[:-1]]
    for k in(1,2,3,4,5,6):
        s=np.zeros(len(o),bool); s[k:]=o[k:]==o[:-k]; pt=np.roll(t,k); pr=np.roll(r,k); m=big&s; exp=[]
        for ref,nm in((pt,'前の刺激'),(pr,'前の答え')):
            d=w(r-ref)[m]; f=(np.abs(d)<10).mean(); sh=[]; 
            for _ in range(200): sh.append((np.abs(w(r[m]-rng.permutation(ref[m])))<10).mean())
            exp.append(f'{nm} {f:.3f} (入替 {np.mean(sh):.3f}±{np.std(sh):.3f})')
        print('   ',k,'回前',*exp)
panels(L,S+'p2.png',cols=4,w=360,h=360,r=1)
