import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from tools.stimuli import two_motions, two_orientations, to_srgb8
OUT = Path(__file__).parent; fig, ax = plt.subplots(3, 4, figsize=(13, 10))
for j, (n1, n2) in enumerate([(0, 0), (0, 1), (1, 0), (1, 1)]):
    t = f"noise: part 1 {'on' if n1 else 'off'}, part 2 {'on' if n2 else 'off'}"
    for i, lay in enumerate(("overlap", "center_ring")):
        s = two_motions(jitter=(15 * n1, 15 * n2), layout=lay, n_frames=16)
        ax[i, j].imshow(to_srgb8(s.image.max(0))); ax[i, j].set_title(t if i == 0 else "centre / ring version", fontsize=9)
        if j == 1: s.save(OUT / f"motion_{lay}.gif")
    s = two_orientations(bandwidth=(4 + 10 * n1, 4 + 10 * n2)); ax[2, j].imshow(to_srgb8(s.image), cmap="gray", vmin=0, vmax=255); ax[2, j].set_title("orientation (secondary)", fontsize=9)
for a in ax.flat: a.axis("off")
fig.text(.5, .005, "Rows 1-2: 16 frames superimposed, so each streak is one dot's path.", ha="center", fontsize=9)
fig.tight_layout(rect=(0, .02, 1, 1)); fig.savefig(OUT / "stimuli.png", dpi=75)
