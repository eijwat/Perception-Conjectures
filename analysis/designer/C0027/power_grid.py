"""Power grid for C0027. Argument: which third of the grid (0, 1, 2; may run together), then `merge`."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import pandas as pd
from tools.power_corr import decision_power
HERE = Path(__file__).parent
if sys.argv[1] == "merge":
    pd.concat([pd.read_csv(HERE / f"power_part{i}.csv") for i in range(3)]).sort_values(["n", "rel1", "rho1", "rho2"]).round(3).to_csv(HERE / "power_grid.csv", index=False)
    sys.exit()
part = int(sys.argv[1]); rows = []
# reliability pairs (10 ms, 500 ms); published test-retest range for 8 contrast effects: 0.32-0.78
REL = [(.35, .5), (.5, .6), (.65, .75), (.8, .8)]
TRUE = [(.1, .1), (.25, .1), (.35, .1), (.5, .1), (.5, .2)]
cells = [(n, r, t) for n in (120, 200, 300, 450) for r in REL for t in TRUE]
for i, (n, r, t) in enumerate(cells):
    if i % 3 == part:
        rows.append(decision_power(n, t[0], t[1], r[0], r[1], nsim=1000, seed=i))
pd.DataFrame(rows).to_csv(Path(__file__).parent / f"power_part{part}.csv", index=False)
