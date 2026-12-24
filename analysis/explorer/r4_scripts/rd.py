import csv,numpy as np,warnings; warnings.filterwarnings('ignore')
def rd(f,num=True):
    t=open(f,encoding='utf-8-sig',errors='ignore'); h=t.readline(); d=';' if h.count(';')>h.count(',') else ','; t.seek(0); r=list(csv.reader(t,delimiter=d)); H=[x.strip().strip('\ufeff') for x in r[0]]; r=[q for q in r[1:] if len(q)==len(H)]; o={}
    for i,k in enumerate(H):
        c=[q[i] for q in r]; v=[]; bad=0
        for x in c:
            try: v.append(float(x))
            except: v.append(np.nan); bad+= x.strip() not in('','NaN','NA','nan')
        o[k]=np.array(v) if bad<len(c)*.02 else np.array(c)
    return o
