"""メインの独立の確認: 明の縁と暗の縁の検出器(完全な裏返しと仮定)の重みと、静止図の動き。
のこぎり形は重みの差、つり合い図形は重みの和に比例するか。検出器は縁の両側の明るさだけを見る単純な例。"""
import numpy as np
figs = {'のこぎり': np.linspace(0, 1, 9), 'つり合い(.25,.75)': np.array([0, .25, 1, .75]), 'つり合い(1/3,2/3)': np.array([0, 1/3, 1, 2/3])}
dets = {'段差だけ': lambda lo, hi: (hi-lo)**2, '明るい側も効く': lambda lo, hi: (hi-lo)**2*hi}
def S(f, g):
    return sum(g(min(x, y), max(x, y))*np.sign(y-x) for x, y in zip(f, np.roll(f, -1)))
for d, g in dets.items():
    for n, f in figs.items():
        print(d, n, {(wl, wd): round(float(wl*S(f, g)+wd*S(1-f, g)), 4) for wl, wd in ((1, 1), (1, .5), (.5, 1))})
