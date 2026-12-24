"""Brightness baselines: isotropic multi-scale DoG and an ODOG-style oriented normalised model.

SIMPLIFIED IMPLEMENTATIONS, not reproductions of published code. The oriented model follows the
general recipe of oriented difference-of-Gaussians filtering (7 octave scales, 6 orientations,
frequency weight f**0.1, RMS normalisation per orientation) but the grid, padding, luminance input
and normalisation region are our own choices.
"""
import numpy as np
from scipy import fft as sfft
from scipy.ndimage import gaussian_filter

SIGMAS = 1.5 / 2.0 ** np.arange(7)      # centre sigma, deg; the finest peaks near 6.5 cpd


def _spectrum(img, ppd, pad_deg):
    p = int(round(pad_deg * ppd))
    H, W = img.shape
    h, w = sfft.next_fast_len(H + 2 * p, True), sfft.next_fast_len(W + 2 * p, True)
    # pad with the mean border luminance: a uniform wall around the display
    edge = np.concatenate([img[0], img[-1], img[:, 0], img[:, -1]]).mean()
    z = np.zeros((h, w))
    z[p:p + H, p:p + W] = img - edge
    fy = -sfft.fftfreq(h)[:, None] * ppd     # y up
    fx = sfft.rfftfreq(w)[None] * ppd
    return sfft.rfft2(z), fx, fy, lambda S: sfft.irfft2(S, (h, w))[p:p + H, p:p + W]


def _luma(img):
    img = np.asarray(img, float)
    return img @ np.array([0.2126, 0.7152, 0.0722]) if img.ndim == 3 else img


def dog(img, ppd, sigmas=SIGMAS, surround=2.0, slope=0.1, pad_deg=6.0):
    """Sum of isotropic centre-surround responses."""
    F, fx, fy, inv = _spectrum(_luma(img), ppd, pad_deg)
    f2 = 2 * np.pi ** 2 * (fx ** 2 + fy ** 2)
    G = sum((1 / s) ** slope *
            (np.exp(-f2 * s ** 2) - np.exp(-f2 * (surround * s) ** 2)) for s in sigmas)
    return inv(F * G)


def oriented_responses(img, ppd, sigmas=SIGMAS, n_ori=6, slope=0.1, pad_deg=6.0):
    """Unnormalised oriented responses, one map per orientation (linear in the image)."""
    F, fx, fy, inv = _spectrum(_luma(img), ppd, pad_deg)
    a = 2 * np.pi ** 2
    for k in range(n_ori):
        t = np.pi * k / n_ori
        u, v = fx * np.cos(t) + fy * np.sin(t), -fx * np.sin(t) + fy * np.cos(t)
        G = sum((1 / s) ** slope * (np.exp(-a * s ** 2 * (u ** 2 + v ** 2))
                                    - np.exp(-a * s ** 2 * (u ** 2 + 4 * v ** 2))) for s in sigmas)
        yield inv(F * G)


def odog(img, ppd, sigmas=SIGMAS, n_ori=6, slope=0.1, norm="global", local_sigma=4.0, pad_deg=6.0):
    """Oriented filters (surround stretched 2:1), summed over scale, divided by RMS, summed.

    norm: 'global' (RMS over the image), 'local' (Gaussian window, local_sigma deg) or None.
    """
    out = 0.0
    for r in oriented_responses(img, ppd, sigmas, n_ori, slope, pad_deg):
        if norm == "global":
            r = r / (np.sqrt((r ** 2).mean()) + 1e-9)
        elif norm == "local":
            r = r / (np.sqrt(gaussian_filter(r ** 2, local_sigma * ppd, truncate=2)) + 1e-3)
        out = out + r
    return out


MODELS = {"dog": dog, "odog": odog,
          "odog_unnormalised": lambda i, p: odog(i, p, norm=None),
          "odog_local": lambda i, p: odog(i, p, norm="local")}


def brightness_effect(stim, model="odog"):
    """Predicted a - b brightness in units of the response SD (positive = usual human direction)."""
    r = MODELS[model](stim.image, stim.ppd) if isinstance(model, str) else model(stim.image, stim.ppd)
    a, b = stim.geometry["mask_a"], stim.geometry["mask_b"]
    return float((r[a].mean() - r[b].mean()) / (r.std() + 1e-9))
