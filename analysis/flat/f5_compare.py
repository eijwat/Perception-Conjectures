"""二人の表を合わせる。共通の量だけ。"""
import csv,numpy as np
Q=['明るさ','色相','彩度','傾き','曲がり','長さ・大きさ','間隔','位置','動きの有無','動きの向き','速さ','奥行き・凹凸','輪郭の有無','図と地','個数','順番','つながり','形','時間'];ix={q:i for i,q in enumerate(Q)};ix['つながり・遮蔽']=ix['つながり'];n=len(Q)
M=[np.zeros((n,n),int) for _ in 'ab']
for k,(f,ok) in enumerate([('coder1',lambda r:r['区分']=='束'),('coder2',lambda r:True)]):
    for r in csv.DictReader(open(f'data/analysis/flat5/{f}.csv')):
        if ok(r) and r['A'] in ix and r['B'] in ix: M[k][ix[r['A']],ix[r['B']]]+=1
X=[(m>0)&~np.eye(n,dtype=bool) for m in M];a,b=X;off=n*(n-1)
po=(a==b)[~np.eye(n,dtype=bool)].mean();pe=(a.sum()*b.sum()+(off-a.sum())*(off-b.sum()))/off**2
print('欄',off,'一人目',a.sum(),'二人目',b.sum(),'両方',(a&b).sum(),'一致の度合い κ',round((po-pe)/(1-pe),2))
print('二人とも認めた欄:',[f'{Q[i]}→{Q[j]}' for i,j in zip(*np.where(a&b))])
out=[x.sum(1)-x.sum(0) for x in X];print('原因になる数−狂う数',{q:(int(out[0][i]),int(out[1][i])) for q,i in ix.items() if q in Q},'二人の相関',np.corrcoef(*out)[0,1].round(2))
rng=np.random.default_rng(0)
def null(x,N=1000):
    o=[];y=x.copy();e=list(zip(*np.where(y)))
    for t in range(N*20):
        i,j=rng.integers(len(e),size=2);(p,q),(r,s)=e[i],e[j]
        if p!=s and r!=q and not y[p,s] and not y[r,q] and (p,q)!=(r,s): y[p,q]=y[r,s]=0;y[p,s]=y[r,q]=1;e[i],e[j]=(p,s),(r,q)
        if t>2000 and t%20==0:o.append((y&y.T).sum()//2)
    return np.array(o)
for nm,x in (('一人目',a),('二人目',b),('二人とも',a&b),('どちらか',a|b)):
    r=(x&x.T).sum()//2;z=null(x);print(nm,'両方向の組',r,'偶然なら',z.mean().round(1),'±',z.std().round(1),'p(偶然の方が多い)',(z>=r).mean().round(3))
both=a&b;print('二人とも両方向:',[f'{Q[i]}⇄{Q[j]}' for i,j in zip(*np.where(both&both.T)) if i<j])
