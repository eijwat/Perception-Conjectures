"""C0019: 対立説だけで「人×場所の再現する分散 / 人の分散」がどこまで出るか。推測の数字を使う手計算の確認。"""
import numpy as np
ecc=4.
print('人の錯視量の変動係数を0.3とする(推測)。錯視量が偏心度の p 乗で変わるとき')
print('固視のずれ(日をまたいで同じ, 度) -> 比')
rng=np.random.default_rng(1); th=np.arange(8)*np.pi/4
for p in (1,2):
    for d in (.2,.5,1.,1.5,2.):
        ph=rng.uniform(0,2*np.pi,20000)[:,None]
        e=np.hypot(ecc*np.cos(th)-d*np.cos(ph),ecc*np.sin(th)-d*np.sin(ph)); s=(e/ecc)**p
        s=s/s.mean(1,keepdims=True); s=s-s.mean(0); s=s-s.mean(1,keepdims=True)
        print(' p',p,'d',d,'比 %.3f'%((s**2).sum()/20000/7/.09))
print('局所の感度(またはV1の広さ)が人×場所で変動係数 j, 錯視量 ∝ 感度^a のとき 比=(a j)^2/0.09')
for a in (.5,1.): print(' a',a,{j:round((a*j)**2/.09,2) for j in(.1,.2,.3,.4)})
print('同じ場所での錯視どうしの相関: 二つの錯視が同じ感度を共有する割合 h1,h2 なら sqrt(h1 h2) ->',{h:h for h in(.2,.5,.8)},'錯視の仕組みを共有しなくても出る')
