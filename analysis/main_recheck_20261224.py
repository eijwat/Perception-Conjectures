"""メインの確認(批判AIのコードは使わない)。人のデータではない。
1) C0003: 引き算で抑え合う模型。山 f のずれを1次で書くと d_t = K w g_s/g_t、d_s = K w g_t/g_s、JND は 1/g。比 = (JND_t/JND_s)^2。
   直接の計算では、ピークの位置を細かい格子で読む。
2) C0002: 一枚の地図が試行ごとに揺れても、P(A>B)+P(B>C)+P(C>A) は 1〜2 の外へ出ない。
   地図の混合をでたらめに作り、差が最大のものを山登りで探しても破れないことを見る。"""
import numpy as np
from scipy.stats import norm
x = np.linspace(-60, 60, 240001)
f = lambda u, s: np.exp(-u * u / 2 / s ** 2)
def peak(g_own, g_other, D, w=.03): return x[np.argmax(g_own * f(x, 12) - w * g_other * f(x - D, 20))]
print("C0003 相手の強さを変えたときの比 / (JND比)^2")
for gt, gs in ((1, 1), (1, .5), (.5, 1), (1, 1/3)):
    dt, ds = -peak(gt, gs, 25), peak(gs, gt, -25)
    print(f"  g_t={gt:.2f} g_s={gs:.2f}: d_t={dt:.3f} d_s={ds:.3f} 比={dt/ds:.3f}  法則={(gs/gt)**2:.3f}")
rng = np.random.default_rng(3)
def total(m, p, s): return sum(p @ norm.cdf((m[:, i] - m[:, j]) / s) for i, j in ((0, 1), (1, 2), (2, 0)))
best = 0
for _ in range(3000):
    k = rng.integers(1, 6); m = rng.normal(0, 4, (k, 3)); p = rng.dirichlet(np.ones(k)); s = rng.uniform(.05, 2)
    b = total(m, p, s)
    for _ in range(60):
        m2 = m + rng.normal(0, 1, m.shape); t = total(m2, p, s)
        if t > b: m, b = m2, t
    best = max(best, b)
print(f"C0002 揺れる一枚の地図での三つの率の和の最大(山登り3000回) = {best:.4f}(理屈の上限 2)")
