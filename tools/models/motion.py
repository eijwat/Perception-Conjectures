"""Motion baselines: opponent motion energy, gradient flow with a slow prior, flash-lag read-outs.

Simplified implementations; filter shapes are standard textbook forms, parameters are our choice.
"""
import numpy as np
from math import factorial
from scipy.signal import fftconvolve


def temporal_filters(fps, k=100.0, dur=0.3):
    t = np.arange(int(dur * fps)) / fps

    def h(n):
        f = (k * t) ** n * np.exp(-k * t) * (1 / factorial(n) - (k * t) ** 2 / factorial(n + 2))
        return f / np.sqrt((f ** 2).sum())
    return h(3), h(5)


def motion_energy(frames, ppd, fps, direction=0.0, sf=1.0, sigma=None, k=100.0):
    """(toward, away) energies, each (T, H, W), for `direction` (deg, y up) and its opposite."""
    fr = np.asarray(frames, float)
    fr = fr - fr[0].mean()
    sigma = sigma or 0.4 / sf
    n = int(np.ceil(2.5 * sigma * ppd))
    g = np.arange(-n, n + 1) / ppd
    X, Y = np.meshgrid(g, -g)
    d = np.deg2rad(direction)
    env = np.exp(-(X ** 2 + Y ** 2) / (2 * sigma ** 2))
    ph = 2 * np.pi * sf * (X * np.cos(d) + Y * np.sin(d))
    ev, od = env * np.cos(ph), env * np.sin(ph)
    ev -= env * ev.sum() / env.sum()
    nrm = np.sqrt((ev ** 2).sum())
    pad = np.pad(fr, ((0, 0), (n, n), (n, n)), mode="edge")
    E, O = (fftconvolve(pad, (f / nrm)[None], mode="valid", axes=(1, 2)) for f in (ev, od))
    hf, hs = temporal_filters(fps, k)

    def tc(z, h):
        # start from a steady first frame so that movie onset is not treated as motion
        q = np.concatenate([np.repeat(z[:1], len(h), 0), z])
        return fftconvolve(q, h[:, None, None], axes=0)[len(h):len(h) + len(z)]
    ef, es, of, os_ = tc(E, hf), tc(E, hs), tc(O, hf), tc(O, hs)
    toward = (of - es) ** 2 + (os_ + ef) ** 2       # sign convention fixed with a drifting grating
    away = (of + es) ** 2 + (os_ - ef) ** 2
    return toward, away


def net_motion(stim, direction=0.0, mask=None, **kw):
    """Direction index (toward - away) / (toward + away), -1..1; 0 for a display without motion."""
    p, q = motion_energy(stim.image, stim.ppd, stim.fps, direction, **kw)
    if mask is not None:
        p, q = p[:, mask], q[:, mask]
    p, q = p.sum(), q.sum()
    return float((p - q) / (p + q)) if p + q > 1e-9 else 0.0


def latency_movie(stim, fps=120.0, duration=0.4, base=0.0, extra=0.06, tau=0.03):
    """Neural 'movie' of a STILL image whose low-contrast parts respond later.

    c = L - spatial mean; onset delay = base + extra * (1 - |c| / max|c|), then exponential rise.
    A still image alone has zero motion energy; this front end is what makes a prediction for
    peripheral-drift patterns possible.
    """
    from tools.stimuli import Stimulus
    c = stim.image - np.median(stim.image)
    lat = base + extra * (1 - np.abs(c) / np.abs(c).max())
    t = np.arange(int(duration * fps)) / fps
    s = np.where(t[:, None, None] > lat, 1 - np.exp(-(t[:, None, None] - lat) / tau), 0.0)
    return Stimulus(stim.name + "+latency", c * s, stim.ppd, stim.params, stim.geometry, stim.control, fps)


def slow_flow(frame0, frame1, ppd, fps, mask, prior=0.0):
    """One velocity (vx, vy; deg/s, y up) for the masked region from brightness gradients.

    prior >= 0 adds a preference for slow speed, as a fraction of the mean gradient energy.
    """
    m = (frame0 + frame1) / 2
    gy, gx = np.gradient(m, 1 / ppd)
    gy = -gy
    gt = (frame1 - frame0) * fps
    gx, gy, gt = gx[mask], gy[mask], gt[mask]
    A = np.array([[gx @ gx, gx @ gy], [gx @ gy, gy @ gy]])
    A += np.eye(2) * prior * np.trace(A) / 2
    return np.linalg.solve(A, -np.array([gx @ gt, gy @ gt]))


def flash_lag_prediction(stim, model="latency", delta=0.06):
    """Predicted perceived lead (deg) of the moving bar over the flash.

    latency      : the flash is perceived `delta` later than the moving bar.
    extrapolation: the bar is seen at x + v * delta, v = velocity just before the flash.
    postdiction  : position averaged over `delta` * 2 after the flash.
    """
    t, x = np.asarray(stim.geometry["t"]), np.asarray(stim.geometry["x"])
    ok = ~np.isnan(x)
    t, x, fx = t[ok], x[ok], stim.geometry["flash_x"]
    # after the last frame the bar's last position is all there is
    at = lambda q: np.interp(q, t, x)
    if model == "latency":
        return float(at(delta) - fx)
    if model == "extrapolation":
        pre = t < 1e-9
        v = (x[pre][-1] - x[pre][-2]) / (t[pre][-1] - t[pre][-2]) if pre.sum() > 1 else 0.0
        return float(at(0) + v * delta - fx)
    if model == "postdiction":
        return float(np.mean(at(np.linspace(0, 2 * delta, 50))) - fx)
    raise ValueError(model)
