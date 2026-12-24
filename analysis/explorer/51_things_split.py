"""第4回: THINGS の三つ組の類似判断(CC BY 4.0)を参加者で二つに分ける。中を見る前に書いた規則。
sha256('round4:things:'+subject_id) が偶数=眺める(view.npz)、奇数=確かめる(件数だけ数え、値は保存も表示もしない)。
年齢・性別・日付の列は読み捨てる。"""
import hashlib,json,csv,time,numpy as np
D='/home/deephp/Claude/Perception-Conjectures/data/gaze/things/'
c={}; h=lambda s:c.setdefault(s,int(hashlib.sha256(('round4:things:'+s).encode()).hexdigest(),16)%2)
f=open(D+'triplets_raw.csv',encoding='utf-8',errors='replace'); head=f.readline(); dl='\t' if '\t' in head else ','; H=[x.strip().strip('"') for x in head.split(dl)]
use=[H.index(k) for k in('image1','image2','image3','choice','RT','noise_ceiling','HIT_nr','trial_nr','dataset')]; S=H.index('subject_id')
o=[];ids=[];idx={};n=[0,0];bad=0
num=lambda x: float(x) if x not in('','NaN','nan','NA') else np.nan
for r in csv.reader(f,delimiter=dl):
    q=h(r[S].strip()); n[q]+=1
    if q: continue
    try: o.append([num(r[k]) for k in use]); ids.append(idx.setdefault(r[S].strip(),len(idx)))
    except ValueError: bad+=1
np.savez(D+'view.npz',X=np.array(o,dtype=np.float32),s=np.array(ids,dtype=np.int32),cols=np.array(['image1','image2','image3','choice','RT','noise_ceiling','HIT_nr','trial_nr','dataset']))
R=dict(規則='sha256(round4:things:+subject_id) 偶数=見 奇数=確',時刻=time.strftime('%F %T %Z'),参加者={'見':sum(v==0 for v in c.values()),'確':sum(v==1 for v in c.values())},試行={'見':n[0],'確':n[1]},読めない行=bad)
json.dump(R,open('things_split.json','w'),ensure_ascii=False,indent=0); print(R)
