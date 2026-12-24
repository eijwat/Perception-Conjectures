import sys; S='/tmp/claude-1000/s/935508698358/scratchpad/explorer/'; sys.path.insert(0,S); import numpy as np; from v8 import load
P='data/gaze/confdb/data_'
for n,s,st,L in(('Samaha_2017_exp3',14,171,29),('Maniscalco_2017_expt1',2,72,11),('Lebreton_2018',4004,18,12),('OHora_unpub_1',743,32,11),('Gajdos_2019',13,18,12),('Mei_2019_Exp2','OE',0,6),('Reyes_2015',27,346,7)):
    a,g,acc=load(P+n+'.csv'); i=[j for j in g if str(a['Subj_idx'][j[0]]) in(str(s),str(float(s)) if not isinstance(s,str) else s)][0]; i=i[np.isfinite(acc[i])]; c=a.get('Confidence')
    A,B=max(0,st-8),min(len(i),st+L+8); print(n,s,'全体',round(acc[i].mean(),2),'区間',st,'〜',st+L)
    for lab,v in(('刺激',a['Stimulus']),('答え',a['Response']),('正誤',acc),('自信',c)): print('  ',lab,' '.join(str(int(q)) if np.isfinite(q) and q==int(q) else f'{q:.2f}' for q in v[i[A:B]]))
    b=len(i)//10 or 1; print('   10等分の正答',[round(float(acc[i[j*b:(j+1)*b]].mean()),2) for j in range(10)])
