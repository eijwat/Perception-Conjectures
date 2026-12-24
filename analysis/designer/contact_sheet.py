"""Contact sheets of all generators, controls and morphs."""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from tools.stimuli import REGISTRY, MORPHS, make, morph, to_srgb8
OUT = Path(__file__).parent
F = ImageFont.load_default(13)
W = 300

def tile(im, label):
    if im.ndim == 4 or im.ndim == 3 and im.shape[2] != 3:
        T = len(im); im = np.concatenate([im[0], im[T // 2], im[-1]], 1)
    p = Image.fromarray(to_srgb8(im)).convert("RGB"); p.thumbnail((W, W), Image.LANCZOS)
    t = Image.new("RGB", (W + 10, W + 30), (255, 255, 255))
    t.paste(p, (5, 5 + (W - p.height) // 2))
    ImageDraw.Draw(t).text((5, W + 10), label, fill=(0, 0, 0), font=F)
    return t

def sheet(ts, cols, path):
    rows = -(-len(ts) // cols)
    s = Image.new("RGB", (cols * (W + 10), rows * (W + 30)), (255, 255, 255))
    for i, t in enumerate(ts): s.paste(t, ((i % cols) * (W + 10), (i // cols) * (W + 30)))
    s.save(path)

small = dict(structure_from_motion=dict(n_frames=9), drifting_grating=dict(duration=.05), necker={})
main, ctl = [], []
for n, g in REGISTRY.items():
    t0 = time.time(); s = make(n, **small.get(n, {})); print(f"{n:24s} {s.image.shape} {time.time()-t0:.2f}s")
    main.append(tile(s.image, n))
    for c in g.controls: ctl.append(tile(make(n, control=c, **small.get(n, {})).image, f"{n}: {c}"))
half = len(main) // 2 + 1
sheet(main[:half], 4, OUT / "contact_1.png"); sheet(main[half:], 4, OUT / "contact_2.png")
sheet(ctl, 6, OUT / "contact_controls.png")
sheet([tile(morph(n, t).image, f"{n} t={t:.2f}") for n in MORPHS for t in np.linspace(0, 1, 5)], 5, OUT / "contact_morphs.png")
