"""メインの独立の計算: C0028_conv の生の値から主な対比を出し直す（analysis.py は使わない）。
後半（図形ごと、学習の質との関係）は計画になかった補助の計算で、判定には使わない。"""
import glob
import numpy as np, pandas as pd
R = "analysis/designer/C0028_conv/runs/"
d = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(R + "illusion_*.csv"))])
q = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(R + "quality_*.csv"))])
assert len(d) == 960 and d.seed.nunique() == 240 and not d.isna().any().any()
w = [c for c in d if c.startswith("white")]
d["W"] = d[w].mean(axis=1)
def ci(x):
    x = np.asarray(x); h = 1.96 * x.std(ddof=1) / len(x) ** .5
    return f"{x.mean():+.3f} [{x.mean()-h:+.3f}, {x.mean()+h:+.3f}]"
P = d.pivot(index="seed", columns="condition")
pairs = [("a", "b"), ("light", "none"), ("light", "b"), ("a", "light"), ("a", "none"), ("b", "none")]
print("9種の平均の対比（正規近似の95%）")
for x, y in pairs: print(f"  {x}-{y}: {ci(P['W'][x]-P['W'][y])}  正の種 {(P['W'][x]>P['W'][y]).mean():.2f}")
print("条件ごとの平均\n", d.groupby("condition")[["W"] + [c for c in d if c[:3] in ("sbc", "che")]].mean().round(3).T)
print("図形ごと\n", d.groupby("condition")[w].mean().round(3).T)
Q = q.pivot(index="seed", columns="condition", values="r2")
print("補助: 種ごとの R2 の差と錯視の差の相関")
for x, y in pairs[:2]:
    print(f"  {x}-{y}: r={np.corrcoef(Q[x]-Q[y], P['W'][x]-P['W'][y])[0,1]:+.2f}")
for c in Q: print(f"  条件の中 {c}: r={np.corrcoef(Q[c], P['W'][c])[0,1]:+.2f}")
