"""Many PredNets of the published design trained side by side in one GPU pass (grouped convolutions).

The equations follow the published class (error units, ConvLSTM with convolutional cell-state terms, bottom-up then
top-down order); check() shows that the same weights give the same output as that class. Our one change is the start:
the output layer's bias is 0.5 in all three colours, so that no colour channel is cut off for good at the first steps."""
import core as K
import numpy as np
import torch
import torch.nn.functional as F


class Nets:
    def __init__(self, seeds, channels, mid_start=True, device="cuda"):
        """One network per entry of seeds; equal seeds give equal starting weights."""
        self.M, self.c, self.L = len(seeds), channels, len(channels)
        states = {}
        for s in set(seeds):
            net = K.make_net(s, channels=channels, device="cpu")
            if mid_start:
                torch.nn.init.constant_(net.conv0[0].bias, .5)
            states[s] = net.state_dict()
        names = [k for k in states[seeds[0]] if "wc_blank" not in k]
        self.p = {k: torch.cat([states[s][k] for s in seeds]).to(device).requires_grad_() for k in names}

    def conv(self, name, x):
        return F.conv2d(x, self.p[name + "weight"], self.p[name + "bias"], padding=1, groups=self.M)

    def join(self, *xs):
        B, h, w = xs[0].shape[0], *xs[0].shape[-2:]
        return torch.cat([x.reshape(B, self.M, -1, h, w) for x in xs], 2).reshape(B, -1, h, w)

    def cell(self, l, x, h, c):
        q = f"cell{l}.weight_ih", f"cell{l}.weight_hh", f"cell{l}.weight_ch"
        a, b, d = (F.conv2d(v, self.p[k], self.p[k.replace("weight", "bias")], padding=1, groups=self.M) for v, k in zip((x, h, c), q))
        B, hh, ww = x.shape[0], *x.shape[-2:]
        a = (a + b).reshape(B, self.M, 4, -1, hh, ww)
        d = d.reshape(B, self.M, 3, -1, hh, ww)
        i, f, g, o = torch.sigmoid(a[:, :, 0] + d[:, :, 0]), torch.sigmoid(a[:, :, 1] + d[:, :, 1]), torch.tanh(a[:, :, 2]), torch.sigmoid(a[:, :, 3] + d[:, :, 2])
        c = f * c.reshape(i.shape) + i * g
        return (o * torch.tanh(c)).reshape(B, -1, hh, ww), c.reshape(B, -1, hh, ww)

    def __call__(self, x):
        """x (networks, B, T, 3, h, w). Returns the predictions of frames 2..T and the same before the cut to 0..1."""
        x = x.permute(1, 2, 0, 3, 4, 5).flatten(2, 3)
        B, T, h, w = x.shape[0], x.shape[1], *x.shape[-2:]
        z = lambda l, k: x.new_zeros(B, self.M * self.c[l] * k, h >> l, w >> l)
        R, C, P = ([z(l, 1) for l in range(self.L)] for _ in range(3))
        out, raw = [], []
        for t in range(T - 1):
            a, E = x[:, t], []
            for l in range(self.L):
                E.append(self.join(F.relu(P[l] - a), F.relu(a - P[l])))
                if l + 1 < self.L:
                    a = F.max_pool2d(self.conv(f"update_A{l}.0.", E[l]), 2)
            for l in reversed(range(self.L)):
                i = self.join(E[l], F.interpolate(R[l + 1], scale_factor=2)) if l + 1 < self.L else E[l]
                R[l], C[l] = self.cell(l, i, R[l], C[l])
                q = self.conv(f"conv{l}.0.", R[l])
                P[l] = F.relu(q) if l else q.clamp(0, 1)
            out.append(P[0]), raw.append(q)
        f = lambda v: torch.stack(v, 1).reshape(B, T - 1, self.M, 3, h, w).permute(2, 0, 1, 3, 4, 5)
        return f(out), f(raw)


class ManyVideos:
    """One video stream per seed, shown in several colourings (networks ordered seed by seed)."""

    def __init__(self, seeds, looks, **kw):
        self.v = [K.Videos(s, [0, 0, 0], [0, 0, 0], **kw) for s in seeds]
        obj, gnd = (torch.tensor(np.array([[look[i] for look in group] for group in looks]), dtype=torch.float32, device="cuda") for i in (0, 1))
        self.obj, self.gnd = (q[:, :, None, None, :, None, None] for q in (obj, gnd))

    def batch(self, B, T=21):
        n, m = zip(*[v.parts(B, T) for v in self.v])
        n, m = torch.stack(n)[:, None], torch.stack(m)
        return torch.where(m[:, None, :, :, None], self.obj, self.gnd + n).flatten(0, 1), m


def train_step(net, opt, x, clip=1.):
    with torch.autocast("cuda", dtype=torch.bfloat16):
        y = net(x)[0]
    loss = ((y.float() - x[:, :, 1:]) ** 2).mean((1, 3, 4, 5)).sum(1)                    # per network, summed over frames
    opt.zero_grad(set_to_none=True)
    loss.sum().backward()
    if clip:                                                                               # each network on its own
        g = [p.grad.reshape(net.M, -1) for p in net.p.values()]
        size = torch.stack([(q ** 2).sum(1) for q in g]).sum(0).sqrt()
        k = (clip / (size + 1e-9)).clamp(max=1)[:, None]
        for q in g:
            q.mul_(k)
    opt.step()
    return loss.detach()


def skill(net, videos, B=20):
    """No top involved. Per network: error of the last frame, and front skill = 1 - error / error of the mean background,
    over the pixels that a square enters in the last frame."""
    x, m = videos.batch(B)
    with torch.no_grad():
        y = net(x)[0][:, :, -1].float()
    S, per = len(m), net.M // len(m)
    new = (m[:, None, :, -1] & ~m[:, None, :, -2])[:, :, :, None].float()
    x = x[:, :, -1].reshape(S, per, B, 3, *x.shape[-2:])
    y = y.reshape(x.shape)
    gnd = videos.gnd[:, :, :, 0]
    e, e0 = ((((q - x) ** 2) * new).sum((2, 3, 4, 5)) for q in (y, gnd))
    return ((y - x) ** 2).mean((2, 3, 4, 5)).flatten().cpu().numpy(), (1 - e / e0).flatten().cpu().numpy()


def arc_colours(net, kind, ends=(17, 18, 19, 20)):
    """{(sequence, arc): (networks, 2, 3)}: as core.arc_colours, row 0 cut to 0..1, row 1 before the cut."""
    got = {}
    for name, f, masks in K.top_sequences(kind, ends):
        x = torch.tensor(f[None, None, :, None].repeat(3, 3), device="cuda").expand(net.M, *[-1] * 5)
        with torch.no_grad():
            y = torch.stack([q[:, 0, -1] for q in net(x)], 1).float()
        for arc, (m, _) in masks.items():
            got.setdefault((name, arc), []).append(y[..., torch.tensor(m, device="cuda")].mean(-1).cpu().numpy())
    return {k: np.mean(v, 0) for k, v in got.items()}


def check(channels=(3, 24, 48, 96)):
    x = torch.rand(3, 2, 9, 3, 64, 80, device="cuda")
    many = Nets([5, 6, 7], channels, mid_start=False)
    with torch.no_grad():
        y = many(x)[0][:, :, -1]
        one = torch.stack([K.make_net(s, channels=channels)(x[i])[0] for i, s in enumerate((5, 6, 7))])
    return (y - one).abs().max().item()


if __name__ == "__main__":
    import time
    print("largest difference from the published class", check())
    for M, B in ((10, 8), (30, 8), (20, 20)):
        v = ManyVideos(list(range(M // 5)), [[K.colours(0, "grey")] * 5] * (M // 5))
        net = Nets([s for s in range(M // 5) for _ in range(5)], (3, 24, 48, 96))
        opt = torch.optim.Adam(net.p.values(), lr=1e-3, fused=True)
        torch.cuda.reset_peak_memory_stats()
        for _ in range(3):
            train_step(net, opt, v.batch(B)[0])
        torch.cuda.synchronize(); t = time.time()
        for _ in range(8):
            train_step(net, opt, v.batch(B)[0])
        torch.cuda.synchronize()
        print(M, B, "ms per network step %.1f" % ((time.time() - t) / 8 / M * 1000), "GB %.1f" % (torch.cuda.max_memory_allocated() / 1e9), flush=True)
