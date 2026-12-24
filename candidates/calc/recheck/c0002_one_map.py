"""C0002 の点検: 比べる相手によらない値を持つが、値が試行ごと(または人ごと)に揺れるモデル。
どの試行でも頭の中には一枚の地図しかない。B の見え方だけが二通りに入れ替わる(層の解釈の交代など)。
A−B と B−C の両方が五分五分でも、C−A は五分五分にならないことを示す。人のデータではない。"""
import numpy as np
from math import erf,sqrt
from scipy.optimize import brentq
from scipy.stats import norm
P=lambda d,s: norm.cdf(d/s)
s=1.0                               # 一対の比較の雑音(JND 単位)
print('B の二つの見えの隔たり h(JND)・割合 q ごとに、A を B と、C を B と五分五分にできる範囲(48〜52%)と、C>A の率')
for h in(0,1,2,3,4,6):
  for q in(.5,.4):
    g=lambda x:q*P(x+h/2,s)+(1-q)*P(x-h/2,s)      # P(x > B)
    lo=brentq(lambda x:g(x)-.48,-20,20); hi=brentq(lambda x:g(x)-.52,-20,20)
    print(f'h={h} q={q}: A,C の幅 {hi-lo:.2f} JND, P(C>A) 最大 {P(hi-lo,s):.2f}, 傾き(中央, %/JND) {100*(g((lo+hi)/2+.05)-g((lo+hi)/2-.05))/.1:.1f}')
print('S(三つのずれの和, プロビット)の判定線 0.126 と比べる')
for h in(0,2,3,4,6):
    g=lambda x:.5*P(x+h/2,s)+.5*P(x-h/2,s); lo=brentq(lambda x:g(x)-.48,-20,20)
    a,c=lo,-lo; S=norm.ppf(g(a))+norm.ppf(1-g(c))+norm.ppf(P(c-a,s)); print(f'h={h}: P(A>B)={g(a):.3f} P(B>C)={1-g(c):.3f} P(C>A)={P(c-a,s):.3f} S={S:.3f}')
# 三つの場所がどれも地図の状態で入れ替わる場合: 状態1と2が半々
a=np.array([0.,0.]); b=np.array([-3.,3.]); c=np.array([1.,1.])
print('例 A=0, B=±3(半々), C=1:',*(f'{np.mean(P(x-y,s)):.3f}' for x,y in((a,b),(b,c),(c,a))),'= P(A>B),P(B>C),P(C>A)')

print()
print('設計どおりの手順(人ごとに B を A に、C を B に合わせ、固定する)でも、同じ向きのずれが残る例')
print('設計の図2(A=暗い膜の下、B=裸、C=明るいもやの下)を想定。割合 p の試行では A の膜が見えて A が h だけ明るく、')
print('別の割合 p の試行では C のもやが見えて C が h だけ暗くなる。indep=二つは独立、excl=同時には起きない。')
print('地図は毎試行一枚で、比べる相手によらない。合わせは十分に正確とする。S の判定線は 0.126')
for h in(.5,1,2,3):
  for p in(.1,.2,.35):
    for kind in('indep','excl'):
      pr=[(1-p)**2,p*(1-p),p*(1-p),p*p] if kind=='indep' else [1-2*p,p,p,0]
      A=np.array([0,h,0,h]); C0=np.array([0,0,-h,-h]); pr=np.array(pr)
      b=brentq(lambda x:pr@P(A-x,s)-.5,-20,20); c=brentq(lambda x:pr@P(b-(C0+x),s)-.5,-20,20)
      q=pr@P(C0+c-A,s); print(f'h={h} p={p} {kind:5s}: P(C>A)={q:.3f}  S={norm.ppf(q):+.3f}')
