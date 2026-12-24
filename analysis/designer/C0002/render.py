import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from tools.stimuli import three_illumination, three_layers, three_penrose, to_srgb8
OUT = Path(__file__).parent; fig, ax = plt.subplots(2, 3, figsize=(13, 8))
for j, (g, ctl, t) in enumerate([(three_illumination, "one_frame", "illumination"), (three_layers, "one_frame", "layers"), (three_penrose, "cut", "impossible triangle")]):
    for i, c in enumerate((None, ctl)):
        s = g(control=c); s.save(OUT / f"{g.__name__}_{'frames' if c is None else 'control'}.png")
        a = ax[i, j]; a.imshow(to_srgb8(s.image), cmap="gray", vmin=0, vmax=255, extent=(-s.image.shape[1] / 80, s.image.shape[1] / 80, -s.image.shape[0] / 80, s.image.shape[0] / 80)); a.axis("off")
        a.set_title(f"{t}: {'frames differ' if c is None else 'control'}", fontsize=11)
        if i == 0:
            for n, (x, y) in zip("ABC", s.geometry["points"]): a.text(x, y, n, color="red", ha="center", va="center", fontsize=11)
fig.text(.5, .01, "Letters are for this figure only. Luminances/sizes are starting values, not matches.", ha="center", fontsize=9)
fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(OUT / "stimuli.png", dpi=75)
