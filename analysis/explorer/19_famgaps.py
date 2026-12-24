"""族 × 性質のすきま: 族の中の割合を、同じ掲載元の他の錯視の割合と比べる (両方の掲載元で少ないものだけ)"""
import importlib,glob
from common import *
from scipy.stats import fisher_exact
F=importlib.import_module('10_families'); G=importlib.import_module('12_gaps'); d=F.data()
B=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(OUT+'biph_*.csv'))])[['i','S48','A48','A48_scr']]; d=d.merge(B,on='i',how='left'); P=G.props(d); P['暗い地に明るい細線(S>.3)']=d.S48>.3; P['明るい地に暗い細線(S<-.3)']=d.S48<-.3; P['色つき(彩度>10)']=d.chroma>10
s=(d.grp=='illusion').values; d=d[s]; P=P[s]; fam=[f for f in d.fam.value_counts().index if f not in('','other')]; R=[]
for f in fam:
    for p in P.columns:
        r=dict(fam=f,prop=p)
        for K in(0,1):
            a=((d.fam==f)&(d.K==K)).values; b=((d.fam!=f)&(d.K==K)).values; r[f'o{K}'],r[f'n{K}']=int(P[p][a].sum()),int(a.sum()); r[f'base{K}']=P[p][b].mean()
        # 標本数はページ数で割り引く
        a=(d.fam==f).values; npg=d.page[a].nunique(); r['pages']=npg; rate=P[p][a].mean(); e=(r['base0']*r['n0']+r['base1']*r['n1'])/a.sum(); r['rate']=rate; r['exp_rate']=e
        r['p']=fisher_exact([[round(rate*npg),npg-round(rate*npg)],[round(e*3000),3000-round(e*3000)]])[1]; R.append(r)
R=pd.DataFrame(R); R['bonf']=(R.p*len(R)).clip(upper=1); R['ratio']=(R.rate+.005)/(R.exp_rate+.005); R.round(4).to_csv(HERE+'family_property_gaps.csv',index=False)
x=R[(R.bonf<.01)&(R.ratio<.35)]; print(x.sort_values('ratio')[['fam','prop','o0','n0','base0','o1','n1','base1','pages','ratio','bonf']].round(3).to_string())
print(R[R.prop.isin(['暗い背景','暗い地に明るい細線(S>.3)','等輝度に近い色の境界','色つき(彩度>10)','白黒反転の対称'])].pivot(index='fam',columns='prop',values='rate').round(2).to_string())
