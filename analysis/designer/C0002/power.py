import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.power_closure import closure_power, claim_power
f = lambda d: {k: round(float(v), 3) for k, v in d.items()}
print("one figure; mu in probit: 0 = 50 %, .05 = 52 %, .1 = 54 %, .15 = 56 %, .2 = 58 %")
for sd in (.2, .4):
    for n, T in ((60, 100), (100, 100), (60, 200), (100, 200), (150, 200)):
        for mu in (0, .05, .1, .15, .2):
            print("sd", sd, "n", n, "trials", T, "mu", mu, "S", f(closure_power(n, T, mu, sd_between=sd)), "| C-A", f(closure_power(n, T, mu, sd_between=sd, use="CA")))
print("whole claim")
for sd in (.2, .4):
    for n, T in ((60, 200), (100, 200), (150, 200)):
        for mus in ((0, 0, 0), (.1, 0, 0), (.2, 0, 0), (.1, .1, .1), (.05, .05, .05)):
            print("sd", sd, "n", n, "trials", T, mus, f(claim_power(n, T, mus, sd_between=sd)))
