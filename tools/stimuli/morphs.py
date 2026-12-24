"""Continuous paths between two illusions, always through one parametric generator.

Cautions: in fraser_cord_to_zollner the odd elements pass through the background luminance near
t=0.5 (they disappear); in white_to_simultaneous_contrast the flanks match the patch at t=0.5.
Several parameters change together along a path, so vary them one at a time before drawing a
causal conclusion.
"""
import numpy as np

from .core import make

# name: (generator, parameters at t=0, parameters at t=1)
MORPHS = {
    "ebbinghaus_to_delboeuf": ("ebbinghaus", dict(ring_morph=0.0), dict(ring_morph=1.0)),
    "fraser_cord_to_zollner": (
        "zollner",
        dict(hatch_angle=10.0, hatch_len=0.8, hatch_width=0.16, hatch_spacing=0.6, main_opacity=0.0,
             polarity_contrast=1.0, bg=0.5),
        dict(hatch_angle=30.0, hatch_len=1.1, hatch_width=0.08, hatch_spacing=0.45, main_opacity=1.0,
             polarity_contrast=0.0, bg=0.5)),
    "white_to_simultaneous_contrast": ("white", dict(flank_mix=0.0), dict(flank_mix=1.0)),
    "hermann_to_scintillating": ("hermann_scintillating", dict(street_lum=1.0, disk_r=0.0),
                                 dict(street_lum=0.3, disk_r=0.21)),
    "checkerboard_to_cafe_wall": ("cafe_wall", dict(shift=1.0), dict(shift=0.5)),
    "drift_reversal": ("peripheral_drift", dict(asymmetry=-1.0), dict(asymmetry=1.0)),
    "muller_lyer_reversal": ("muller_lyer", dict(tilt=-45.0), dict(tilt=45.0)),
    "glare_reversal": ("glare", dict(ramp=-1.0), dict(ramp=1.0)),
}


def morph(name, t, **fixed):
    """Stimulus at position t (0..1) on the path; `fixed` overrides any other parameter."""
    gen, p0, p1 = MORPHS[name]
    return make(gen, **{**{k: (1 - t) * p0[k] + t * p1[k] for k in p0}, **fixed})


def sweep(name, n=7, **fixed):
    return [(float(t), morph(name, t, **fixed)) for t in np.linspace(0, 1, n)]
