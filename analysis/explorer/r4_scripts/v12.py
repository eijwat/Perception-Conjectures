import sys; S='/tmp/claude-1000/s/935508698358/scratchpad/explorer/'; sys.path.insert(0,S); import numpy as np,glob,os; from v8 import load
# 答えの時間で正答が細かく波打つか: 人ごとにゆるい曲線を引き、残りを時間(20ms刻み)で重ねる。二つの独立な半分(人の偶奇)で相関するか
b=np.arange(.2,1.6,.02); H=[np.zeros((2,len(b)-1)) for _ in range(2)]; per={}
for f in sorted(glob.glob('data/gaze/confdb/*.csv')):
    a,g,acc=load(f); n=os.path.basename(f)[5:-4]
    rt=next((a[k] for k in('RT_dec','RT_decConf') if k in a and a[k].dtype.kind=='f'),None)
    if acc is None or rt is None: continue
    if np.nanmedian(rt)>20: rt=rt/1000
    h=np.zeros((2,2,len(b)-1))
    for j,i in enumerate(g):
        i=i[np.isfinite(rt[i])&np.isfinite(acc[i])]
        if len(i)<200: continue
        o=i[np.argsort(rt[i])]; y=acc[o]; K=max(31,len(o)//8|1); k=np.ones(K); s=np.convolve(y,k,'same')/np.convolve(np.ones(len(y)),k,'same'); q=np.digitize(rt[o],b)-1; m=(q>=0)&(q<len(b)-1)
        np.add.at(h[j%2,0],q[m],(y-s)[m]); np.add.at(h[j%2,1],q[m],1)
    per[n]=h; H[0]+=h[0]; H[1]+=h[1]
r=[x[0]/x[1] for x in H]; print('試行数',int(H[0][1].sum()+H[1][1].sum()),'半分どうしの相関',round(np.corrcoef(*r)[0,1],2)); print('残り(%)',np.round(100*(H[0][0]+H[1][0])/(H[0][1]+H[1][1]),1).tolist())
# 時間の値そのものの穴: 1ms刻みで見た頻度のむら
for f in('Rouault_2018_Expt1','Zheng_2023','Prieto_unpub','Schurgin_2018','Lebreton_2018','Jaquiery_unpub','Maniscalco_2017_expt4'):
    a,g,acc=load('data/gaze/confdb/data_'+f+'.csv'); rt=a.get('RT_dec',a.get('RT_decConf')); rt=rt*1000 if np.nanmedian(rt)<20 else rt; x=rt[(rt>400)&(rt<900)]; c=np.histogram(x,np.arange(400,901,1))[0]; F=abs(np.fft.rfft(c-c.mean()))**2/c.sum(); k=np.argmax(F[8:])+8; print(f,'1ms刻みの最大の周期',round(500/k,2),'ms 強さ',round(float(F[k]),1),'(偶然なら約1〜8)')
