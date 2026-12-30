"""となり2つの明るさの表: 左→右の明るさの組ごとに、どれだけ右向きの答えを生むか。網ごとに求め、符号のそろいを見る。"""
import sys;sys.argv=sys.argv[:1]+sys.argv[1:]
sys.path.insert(0,'analysis/seq')
from look import *
from itertools import combinations
print('---- となり2つの表(左→右の組が右向きに生む量)')
for g in (0,1):
    B=[];pa=list(combinations(range(4),2));F=np.stack([((R==a)&(np.roll(R,-1,1)==b)).sum(1)-((R==b)&(np.roll(R,-1,1)==a)).sum(1) for a,b in pa],1).astype(float)
    # 閉じた並びでは「つりあい」の分だけ値が決まらない。最小の長さの解を使う
    W=np.stack([np.linalg.lstsq(F[c],q[c],rcond=None)[0] for q in Q[:,g]]);print('幅',g+1,' '.join(f"{'黒灰薄白'[a]}→{'黒灰薄白'[b]} {np.median(W[:,k]):+.3f}({max((W[:,k]>0).mean(),(W[:,k]<0).mean()):.2f})" for k,(a,b) in enumerate(pa)))
