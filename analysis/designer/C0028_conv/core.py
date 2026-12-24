"""C0028 replication with a convolutional net: scenes, networks and training. Needs only numpy + torch (machine 55).

Scenes and test figures come unchanged from tools/models/occlusion_scenes.py. Many networks are trained
at once on one GPU: every (seed, condition) pair is one network with its own scenes. Within a seed the
four conditions share scenes, starting weights, batch order and mirror/rotation choices.
"""
import importlib.util
import sys
import types
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SCENES = HERE.parents[2] / "tools/models/occlusion_scenes.py"


def _uniform_filter(z, size, mode="nearest"):
    """Stand-in for scipy.ndimage.uniform_filter (scipy is absent on machine 55); same window, checked in the tests."""
    assert mode == "nearest"
    z = np.asarray(z)
    for ax, n in enumerate(size):
        if n > 1:
            pad = [(0, 0)] * z.ndim
            pad[ax] = (n // 2, n - 1 - n // 2)
            c = np.cumsum(np.pad(z, pad, mode="edge").astype("f8"), axis=ax)
            c = np.concatenate([np.zeros_like(np.take(c, [0], ax)), c], ax)
            m = z.shape[ax]
            z = ((np.take(c, range(n, n + m), ax) - np.take(c, range(m), ax)) / n).astype("f4")
    return z


try:
    import scipy.ndimage                                                       # noqa: F401
except ImportError:
    _s, _n = types.ModuleType("scipy"), types.ModuleType("scipy.ndimage")
    _n.uniform_filter = _uniform_filter
    _s.ndimage = _n
    sys.modules.update({"scipy": _s, "scipy.ndimage": _n})
_spec = importlib.util.spec_from_file_location("occlusion_scenes", SCENES)
O = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(O)

CONDITIONS = {"none": "flat", "a": "separate", "b": "shared", "light": "light_only"}
CROP = np.s_[..., 1:, 1:]            # 19 x 19 pixels centred on the target pixel (10, 10)


def scene_images(job):
    """(seed offset, seed, count) -> images (4 conditions, n, 19, 19) and centre reflectance (4, n)."""
    offset, seed, count = job
    s = O.make_scenes(offset + seed, count)
    X, Y = zip(*[O.patches(s, k) for k in CONDITIONS.values()])
    return np.stack(X).reshape(4, count, 20, 20)[CROP].astype("f4"), np.stack(Y).astype("f4")


# ---- networks. Layers are 'valid' convolutions, so 19 x 19 pixels end in exactly one output pixel.
def init(seeds, kernels, width, offset=3_000_000):
    """One weight list per layer, shape (networks, k*k*in, out); the 4 conditions of a seed start equal."""
    import torch
    W, B, c = [], [], 1
    for i, k in enumerate(kernels):
        out = 1 if i == len(kernels) - 1 else width
        gain = 1.0 if out == 1 else 2.0
        w = np.stack([np.random.default_rng([offset + s, i]).normal(0, (gain / (k * k * c)) ** .5, (k * k * c, out)) for s in seeds])
        W.append(torch.tensor(np.repeat(w, 4, 0), dtype=torch.float32))
        B.append(torch.zeros(4 * len(seeds), 1, out))
        c = out
    return W + B


def forward(p, x, kernels):
    """x: (networks, batch, 19, 19) -> predicted reflectance (networks, batch)."""
    import torch
    import torch.nn.functional as F
    n = len(kernels)
    M, N, H = x.shape[0], x.shape[1], x.shape[2]
    z = ((x - 0.25) * 4).transpose(0, 1)                                       # (batch, networks * channels, H, H)
    for i, k in enumerate(kernels):
        w, b = p[i], p[n + i]
        c, out = w.shape[1] // (k * k), w.shape[2]
        w = w.transpose(1, 2).reshape(M * out, c, k, k)
        z = F.conv2d(z, w, b.reshape(M * out), groups=M)
        if i < n - 1:
            z = F.relu(z)
    return torch.sigmoid(z.reshape(N, M)).T


def mirror(x, k):
    """One of the 8 mirror/rotation versions; the centre pixel stays."""
    if k & 4:
        x = x.transpose(-1, -2)
    if k & 2:
        x = x.flip(-1)
    if k & 1:
        x = x.flip(-2)
    return x


def train(seeds, X, Y, kernels, width, steps, batch, lr, device="cuda"):
    """X (networks, n, 19, 19), Y (networks, n) on the device; networks ordered seed by seed, 4 conditions each."""
    import math
    import torch
    p = [q.to(device).requires_grad_() for q in init(seeds, kernels, width)]
    opt = torch.optim.Adam(p, lr=lr, fused=device == "cuda")
    S, n = len(seeds), X.shape[1]
    rngs = [np.random.default_rng(4_000_000 + s) for s in seeds]
    per = n // batch
    net = torch.arange(4 * S, device=device)[:, None]
    for t in range(steps):
        if t % per == 0:                                                       # new order for every pass
            order = torch.tensor(np.stack([r.permutation(n)[:per * batch] for r in rngs]).repeat(4, 0), device=device)
            turn = np.random.default_rng([5_000_000, t]).integers(0, 8, per)   # same for all networks
        i = order[:, (t % per) * batch:(t % per + 1) * batch]
        warm = min(1, (t + 1) / 200)
        for g in opt.param_groups:
            g["lr"] = lr * warm * 0.5 * (1 + math.cos(math.pi * t / steps))
        with torch.autocast(device, dtype=torch.bfloat16):
            q = forward(p, mirror(X[net, i], int(turn[t % per])), kernels)
        loss = ((q.float() - Y[net, i]) ** 2).mean(1).sum()
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
    return [q.detach() for q in p]


def predict(p, x, kernels, block=2000):
    """x: (networks, n, 19, 19)."""
    import torch
    with torch.no_grad():
        return torch.cat([forward(p, x[:, i:i + block], kernels) for i in range(0, x.shape[1], block)], 1)


def probe(p, kernels, pairs, device):
    """{name: (2, 20, 20) pair} -> (networks, probes): first minus second, + = usual human direction."""
    import torch
    x = torch.tensor(np.stack(list(pairs.values())).astype("f4")[CROP].reshape(-1, 19, 19), device=device)
    y = predict(p, x.expand(p[0].shape[0], *x.shape), kernels).reshape(p[0].shape[0], -1, 2)
    return (y[..., 0] - y[..., 1]).cpu().numpy()
