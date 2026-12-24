import sys; S='/tmp/claude-1000/s/935508698358/scratchpad/explorer/'; sys.path.insert(0,S); import numpy as np; from rd import rd
P='data/gaze/confdb/data_'; w=lambda d:(d+90)%180-90; A={}
for n in('Samaha_2017_exp1','Samaha_2017_exp2'): a=rd(P+n+'.csv'); A[n]=(a['Subj_idx'],a['Stimulus'],a['Response'])
a=rd('data/gaze/ori/12699374_SD and SZ-dataset-zenodo.csv'); A['SZ']=(a['obs'],a['theta'],a['resp'])
for n,(o,t,r) in A.items():
    for ax in(0,90):
        s=w(t-ax); q=w(r-ax)
        for lo,hi in((1,5),(5,10),(10,16)):
            k=(np.abs(s)>=lo)&(np.abs(s)<hi)&np.isfinite(q); y=q[k]*np.sign(s[k]); h=np.histogram(y,np.arange(-90,91,10))[0]
            c=y[(y>0)&(y<60)]; v=-y[(y<0)&(y>-60)]; print(n,'軸',ax,f'傾き{lo}-{hi}',h,'| 正しい側 中央値',round(np.median(c),1),'逆の側',round(np.median(v),1),len(v))
