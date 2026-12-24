"""C0033 の審査の二つの指摘を、メインが独立に確かめる。
1) 三つの2値では P(全部同じ) = (3*二つの一致率の平均 - 1)/2 が必ず成り立つ(でたらめな分布で確認)。
2) 物どうしの直接の結びつきがなく、ガウス型の「場面の状態」g とだけ結びつく模型でも、二つの p から r^2/(r^2+3) が出る。"""
import itertools, numpy as np
rng = np.random.default_rng(0); S3 = np.array(list(itertools.product((-1, 1), repeat=3)))
err = 0
for _ in range(1000):
    w = rng.dirichlet(np.ones(8)*.3); al = w[abs(S3.sum(1)) == 3].sum()
    m = np.mean([w[S3[:, i] == S3[:, j]].sum() for i, j in ((0, 1), (0, 2), (1, 2))]); err = max(err, abs(al-(3*m-1)/2))
print('1) 恒等式からの最大のずれ', err)
g = np.linspace(-15, 15, 60001)
def dist(n, J):
    S = np.array(list(itertools.product((-1, 1), repeat=n)))
    w = np.array([(np.exp(-g*g/2)*np.exp(np.sqrt(J)*g*s.sum())).sum() for s in S]); return S, w/w.sum()
for J in (.2, .549306, .9):
    S, w = dist(2, J); p = w[S[:, 0] == S[:, 1]].sum(); r = p/(1-p); S, w = dist(3, J)
    print('2) p=%.3f 全部そろう: 全体の状態の模型 %.4f / 式 %.4f' % (p, w[abs(S.sum(1)) == 3].sum(), r*r/(r*r+3)))
