"""Feasibility pilot (3 seeds per condition): timing and spread only, NOT the experiment. Arg: seed."""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import numpy as np, pandas as pd
from tools.models.occlusion_scenes import *
seed = int(sys.argv[1]); rows = []
t = time.time(); maps, test = make_scenes(1000 + seed), make_scenes(9000 + seed, 4000); t_maps = time.time() - t
for cond in ("flat", "separate", "shared", "light_only"):
    t = time.time(); (X, Y), (Xt, Yt) = patches(maps, cond), patches(test, cond); t_p = time.time() - t
    for hidden in (4, 32):
        t = time.time(); net = Net(hidden, seed).train(X, Y); t_t = time.time() - t
        rows.append(dict(seed=seed, condition=cond, hidden=hidden, rmse=np.sqrt(np.mean((net.predict(Xt) - Yt) ** 2)), sd=Yt.std(),
            **{f"white_w{w}_h{h}": illusion(net, white_pair(w, h)) for w in (2, 3, 4) for h in (2, 4, 6)},
            **{f"sbc_{s}": illusion(net, contrast_pair(s)) for s in (2, 4, 6)}, **{f"check_{w}": illusion(net, checker_pair(w)) for w in (2, 3, 4)},
            t_maps=t_maps, t_patches=t_p, t_train=t_t))
pd.DataFrame(rows).to_csv(Path(__file__).parent / f"pilot_seed{seed}.csv", index=False)
