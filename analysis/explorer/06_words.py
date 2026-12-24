"""画像の短い説明文(category_note, 自動判定)の形の語 × 主カテゴリーのすきま。語は機械が付けたもの。"""
from common import *
from scipy.stats import poisson
m=load_meta(); m=m[(m.grp=='illusion')&m.category_note.notna()]
SH=dict(checker=r'check(er|ered)',grid=r'\bgrids?\b',ring=r'\brings?\b|concentric|annul',spiral=r'spiral|swirl',radial=r'radial|rays|spokes|sunburst',stripe=r'strip(e|ed|es)|bars?\b|grating',circle=r'circles?|disks?|discs?',ellipse=r'ellips|oval',line=r'\blines?\b',square=r'squares?|diamond',triangle=r'triang',dots=r'\bdots?\b|random-dot',text=r'letters?|text|words?|kanji|characters',heart=r'hearts?',face=r'faces?|portrait|eyes?',gradient=r'gradient|gradation|shading|shaded',cube=r'cubes?|blocks?',snake=r'snakes?|roller|wheels?|gear',photo=r'photo|road|building|street|room',curve=r'curv|wav[ey]|arcs?')
B=pd.DataFrame({k:m.category_note.str.lower().str.contains(v) for k,v in SH.items()}); C=pd.get_dummies(m.category_main)[list('GLCMDKAFIR')]
R=[]
for w in B:
    for c in C:
        r=dict(word=w,cat=c)
        for n,s in(('all',m.K>=0),('K1',m.K==1),('K0',m.K==0)): x,y=B[w][s],C[c][s]; r['o_'+n]=int((x&y).sum()); r['e_'+n]=x.sum()*y.sum()/s.sum()
        R.append(r)
R=pd.DataFrame(R); 
for n in('K1','K0'): R['lr_'+n]=np.log2((R['o_'+n]+.5)/(R['e_'+n]+.5))
R['p']=poisson.cdf(R.o_all,R.e_all)*len(R); R.round(3).to_csv(HERE+'word_category.csv',index=False)
x=R[(R.e_all>8)&(R.lr_K1<-1)&(R.lr_K0<-1)&(R.p<.01)].sort_values('e_all',ascending=False); print(x.round(2).to_string())
