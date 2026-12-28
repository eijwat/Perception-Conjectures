import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('analysis/func/judge.py').read())
import pandas as pd
d=pd.read_csv('data/literature/midd_repo/shuf.csv');d['i']=d.model_id.str[-3:].astype(int);P=d.pivot(index='i',columns='group');gs=[g for g in d.group.unique() if '048' in g or '207' in g] or list(d.group.unique())
shp=P['shuffle_mean_abs_A'][gs].mean(axis=1).values;alp=P['canonical_reflection_abs_A'][gs].mean(axis=1).values
S=lambda a,b:round(float(spearmanr(a,b)[0]),2)
E=[('増40',tab([f'n{i}' for i in ids],L),abs(WW[:,0]),abs(WW[:,1:]).mean(1),abs(WW[:,0])),('公50',tab([f'p{i}' for i in range(50)],list(range(50))),abs(np.array(wp)),shp,alp)]
for lab,(k,M),y,sh,al in E:
    n=len(y);l=M[:,-1];o=np.argsort(l);print('==',lab,gs)
    for f in ('speed2 向','speed4 向','speed1 向','scale6 向','slowfaint 大','speed1 大/比'):
        x=M[:,k.index(f)];B=rng.integers(0,n,(4000,n))
        ci=np.percentile([spearmanr(x[b],y[b])[0] for b in B],[2.5,97.5]).round(2);df=np.percentile([spearmanr(x[b],al[b])[0]-spearmanr(x[b],sh[b])[0] for b in B],[2.5,97.5]).round(2)
        print(f,'全体',S(x,y),ci,'よい半分',S(x[o[:n//2]],y[o[:n//2]]),'悪い半分',S(x[o[n//2:]],y[o[n//2:]]),'誤差をそろえて',part(x[:,None],y,l).round(2)[0],'| 並/でたらめ',S(x,al),S(x,sh),'差',df,'| 誤差と',S(x,l),'| 幅',x.min().round(2),np.median(x).round(2),x.max().round(2))
    x=M[:,k.index('speed2 向')];q=np.argsort(x);print('下から4分の1ずつの|W|中央値',[np.median(y[z]).round(4) for z in np.array_split(q,4)])
    G=[j for j,a in enumerate(k) if a.endswith(' 向')];C=np.corrcoef(rk(M[:,G]).T);print('向きの正しさどうしの相関の中央値',np.median(C[np.triu_indices(len(G),1)]).round(2))
