"""python power.py [part 0-2]. Units: low-noise JND. See tools/power_ratio.py for the model."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.power_ratio import fisher, law_power, total_repulsion
part = int(sys.argv[1]); f = lambda d: " ".join(f"{k}={v:.2f}" for k, v in d.items())
def go(tag, n, T, **k): print(f"{tag:34s} n={n} T={T} {k}: {f(law_power(n, T, **k))}", flush=True)
if part == 0:
    for T in (60, 120, 240): print("trials", T, "best SE of PSE, log JND:", [round(v, 3) for v in fisher(T)])
    for m in (1, 1.3, 1.5, 2):
        for keep in (1, .7, .4):
            x = total_repulsion(1 + m * m, 3, 2.5, keep if m > 1 else 1); print("noise on part 2 x", m, "keep", keep, "part 2 distortion", round(x * m * m / (1 + m * m), 2), "part 1", round(x / (1 + m * m), 2))
    for name, base in (("strong (motion-like, 3 JND)", 3), ("medium (1.5 JND)", 1.5), ("weak (slant/tilt-like, 0.6 JND)", .6)):
        for n in (12, 24, 48): go(name, n, 120, base=base)
if part == 1:
    for m in (1.2, 1.3, 1.5, 2):
        for keep in (.7, .3): go("noise range", 24, 120, noise=m, keep=keep)
    for late in (.3, .6): go("constant late noise, law true", 24, 120, late=late)
    for la in (.3, .6): go("added noise partly late, law true", 24, 120, late_added=la)
if part == 2:
    for n in (24, 48): go("rival: p = 0", n, 120, p=0.); go("rival: p = 1", n, 120, p=1.); go("law with c = 0.5", n, 120, c=.5)
    go("rival: one way", 24, 120, one_way=True)
    for n, T in ((48, 240), (96, 120)): go("weak", n, T, base=.6)
    go("strong, more trials", 24, 240)
