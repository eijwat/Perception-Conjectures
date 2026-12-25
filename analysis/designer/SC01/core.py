"""SC01: training videos, the published PredNet, and Benham's tops (machine 55; numpy, torch, PIL).

The network code, the tops and the red video belong to Ueda, Sinapayen & Watanabe (2026), figshare 30215359, used with
the author's permission. They stay in the private folder PRIVATE and are not part of the repository.
Everything else here is our own.
"""
import math
import os
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image

HERE = Path(__file__).resolve().parent
PRIVATE = Path(os.environ.get("SC01_PRIVATE", HERE.parents[2] / "private/ueda"))
sys.path.insert(0, str(PRIVATE))
import prednet                                                                   # noqa: E402

W, H = 160, 120
E1 = np.array([2, -1, -1]) / 6 ** .5            # chroma axes, orthogonal to (1, 1, 1): E1 = red
E2 = np.array([0, 1, -1]) / 2 ** .5             # E2 = green against blue


def make_net(seed=None, weights=None, channels=(3, 48, 96, 192), device="cuda"):
    """The published network. seed: own starting weights by the class's own rule; weights: the published start."""
    torch.manual_seed(0 if seed is None else seed)
    net = prednet.PredNet(list(channels), device=torch.device(device)).to(device)
    if weights:
        net.load_state_dict(torch.load(weights, weights_only=True, map_location=device))
    for m in net.modules():
        m._forward_hooks.clear()                # these only copy inner values to the CPU
    return net


def train_step(net, opt, x, clip=0):
    """x (B, 21, 3, H, W): published loss = squared error of the 20 predicted frames, summed over frames.
    clip > 0: limit on the gradient's length (ours, not in the published training)."""
    with torch.autocast("cuda", dtype=torch.bfloat16):
        _, e, _ = net(x)
    loss = e.float().mean()
    opt.zero_grad(set_to_none=True)
    loss.backward()
    if clip:
        torch.nn.utils.clip_grad_norm_(net.parameters(), clip)
    opt.step()
    return loss.item()


def chroma(deg, size):
    a = np.deg2rad(deg)
    return size * (np.cos(a) * E1 + np.sin(a) * E2)


def to_chroma(rgb):
    return np.asarray(rgb) @ np.stack([E1, E2]).T


# ---- Benham's top: the published pictures
def load_tops():
    """{'black' | 'white': frames (4, H, W) of 0/1}; frame order 0123 turns counterclockwise (black-arc top)."""
    out = {}
    for kind, s in (("black", ""), ("white", "r")):
        out[kind] = np.stack([np.asarray(Image.open(PRIVATE / f"{i}{s}.jpg").convert("L")) > 127 for i in range(4)]).astype("f4")
    return out


def arc_masks(frames, kind):
    """(4, H, W) masks of the outer and the inner arcs: pixels of arc colour outside the plain half of the disc."""
    y, x = np.mgrid[:H, :W]
    x, y = x - (W - 1) / 2, (H - 1) / 2 - y
    r, ang = np.hypot(x, y), np.degrees(np.arctan2(y, x)) % 360
    dark = frames < .5 if kind == "black" else frames > .5
    inner, outer = [], []
    for f in dark:
        plain = max(range(4), key=lambda q: f[(r < 46) & (((ang - 90 * q) % 360) < 180)].mean())       # which half is plain
        rel = (ang - 90 * plain) % 360
        a = f & (rel > 183) & (rel < 357) & (r < 49)
        inner.append(a & (r < 33)), outer.append(a & (r >= 33))
    return np.stack(outer), np.stack(inner)


def top_sequences(kind="black", ends=(17, 18, 19, 20)):
    """List of (name, frames before (T-1, H, W), {arc: mask in the frame to be predicted}).

    Arcs are named by what their place showed one frame earlier, in units that hold for both turning directions:
    'after_half' = the plain half of the disc; 'after_ground' = the open quarter."""
    f = load_tops()[kind]
    outer, inner = arc_masks(f, kind)
    half = 0. if kind == "black" else 1.
    out = []
    for name, step in (("ccw", 1), ("cw", -1)):
        for T in ends:
            i = (np.arange(T) * step) % 4
            masks = {}
            for where, m in (("inner", inner[i[-1]]), ("outer", outer[i[-1]])):
                masks["after_half" if abs(f[i[-2]][m].mean() - half) < .5 else "after_ground"] = (m, where)
            out.append((name, f[i], masks))
            out.append(("still_" + name, np.repeat(f[i[-1:]], T, 0), masks))
    return out


def arc_colours(net, kind="black", ends=(17, 18, 19, 20)):
    """{(sequence, arc): (2, 3)}: mean RGB on the arc in the last frame, predicted from the frames before it, averaged
    over the 4 positions of the top. Row 0: the prediction, cut to 0..1. Row 1: the same before the cut."""
    got, raw = {}, []
    hook = net.conv0[0].register_forward_hook(lambda m, i, o: raw.append(o))
    for name, f, masks in top_sequences(kind, ends):
        x = torch.tensor(f[None, :, None].repeat(3, 2), device="cuda")
        raw.clear()
        with torch.no_grad():
            y = net(x)[0][0]
        y = torch.stack([y, raw[-1][0]]).float().cpu().numpy()
        for arc, (m, _) in masks.items():
            got.setdefault((name, arc), []).append(y[:, :, m].mean(2))
    hook.remove()
    return {k: np.mean(v, 0) for k, v in got.items()}


# ---- our own training videos, after the description in the paper and the published red video
SIDE = 12
DOT_SD, OBJECT_MEAN, GROUND_MEAN, CHROMA = (float(v) for v in os.environ.get("SC01_LOOK", ".0265 .33 .50 .30").split())
#            name: (squares' chroma, background chroma, angle between them); chroma in units of CHROMA
OVER = 5 / 3                                    # the background's chroma in 'over'; the most that fits inside RGB
CONDITIONS = {"base": (0, 0, 0), "grey": (1, 0, 0), "over": (1, OVER, 0), "plus90": (1, 1, 90), "minus90": (1, 1, -90)}


def colours(hue, condition):
    """(squares' RGB, mean background RGB)."""
    m, g, turn = CONDITIONS[condition]
    return OBJECT_MEAN + chroma(hue, m * CHROMA), GROUND_MEAN + chroma(hue + turn, g * CHROMA)


class Videos:
    """Squares moving at constant speed and bouncing at the edges, on still random coloured dots (new dots per clip)."""

    def __init__(self, seed, obj, ground, h=64, w=80, count=1, sd=DOT_SD, device="cuda"):
        self.g = torch.Generator(device).manual_seed(seed)
        self.obj, self.ground = (torch.tensor(np.asarray(c), dtype=torch.float32, device=device).view(3, 1, 1) for c in (obj, ground))
        self.h, self.w, self.count, self.sd, self.d = h, w, count, sd, device

    def parts(self, B=20, T=21):
        """Dots (B, 1, 3, h, w), mean 0, and the squares' mask (B, T, h, w)."""
        d = self.d
        n = (torch.rand(B, 1, 3, self.h, self.w, 4, generator=self.g, device=d).mean(-1) - .5) * (self.sd * 48 ** .5)
        p = torch.rand(B, self.count, 4, generator=self.g, device=d)
        t = torch.arange(T, device=d)
        a, v = p[..., 2] * 2 * math.pi, .7 + p[..., 3]                                        # .7 to 1.7 pixels per frame
        m = torch.zeros(B, T, self.h, self.w, dtype=torch.bool, device=d)
        for k in range(self.count):
            ax = []
            for j, (s, size) in enumerate(((torch.sin(a), self.h), (torch.cos(a), self.w))):
                room = size - SIDE
                q = (p[:, k, j, None] * room + (s * v)[:, k, None] * t) % (2 * room)
                q = room - (q - room).abs()
                g = torch.arange(size, device=d) + .5
                ax.append((g >= q[..., None]) & (g < q[..., None] + SIDE))
            m |= ax[0][..., None] & ax[1][..., None, :]
        return n, m

    def batch(self, B=20, T=21):
        """(B, T, 3, h, w) and the squares' mask."""
        n, m = self.parts(B, T)
        return torch.where(m[:, :, None], self.obj, self.ground + n), m


def skill(net, videos, clips=100):
    """Training quality, no top involved: error of the last frame, and how well the pixels that a square enters in it are
    predicted: 1 - error / error of answering the mean background."""
    e = e0 = tot = 0.
    for _ in range(clips // 20):
        x, m = videos.batch()
        with torch.no_grad():
            y = net(x)[0].float()
        new = (m[:, -1] & ~m[:, -2])[:, None].float()
        e += (((y - x[:, -1]) ** 2) * new).sum().item()
        e0 += (((videos.ground - x[:, -1]) ** 2) * new).sum().item()
        tot += ((y - x[:, -1]) ** 2).mean().item() / (clips // 20)
    return tot, 1 - e / e0
