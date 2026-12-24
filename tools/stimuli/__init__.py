"""Parametric illusion stimuli drawn from scratch. See core.py for units and conventions."""
from .core import REGISTRY, Canvas, Stimulus, from_record, make, safety_check, to_srgb8
from .frames import (three_illumination, three_layers, three_penrose, two_motions, two_orientations)
from .geometric import (cafe_wall, ebbinghaus, fraser_spiral, muller_lyer, poggendorff, ponzo,
                        tilt_illusion, zollner)
from .lightness import (cornsweet, disk_in_surround, equiluminant, glare, grating_induction, hermann_scintillating, kanizsa, munker,
                        noise_mask, simultaneous_contrast, watercolour, white)
from .motion import (drifting_grating, flash_lag, necker, ouchi, peripheral_drift, stepping_noise,
                     structure_from_motion)
from .morphs import MORPHS, morph, sweep
