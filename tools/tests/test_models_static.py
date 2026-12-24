"""Known successes AND known failures are both pinned, so a changed baseline is noticed."""
import unittest

import _common  # noqa: F401
import numpy as np

from tools import models as M
from tools import stimuli as S


class Brightness(unittest.TestCase):
    def test_uniform_field_gives_zero(self):
        for f in (M.dog, M.odog):
            self.assertLess(np.abs(f(np.full((80, 80), .4), 20)).max(), 1e-6)

    def test_contrast_reversal_flips_sign(self):
        s = S.simultaneous_contrast(ppd=20)
        np.testing.assert_allclose(M.dog(1 - s.image, 20), -M.dog(s.image, 20), atol=1e-9)

    def test_known_successes(self):
        for s in (S.simultaneous_contrast(), S.white(), S.white(patch_h=4.0), S.grating_induction()):
            self.assertGreater(M.brightness_effect(s, "odog"), 0.1, s.name)
        self.assertGreater(M.brightness_effect(S.simultaneous_contrast(), "dog"), 0.1)
        self.assertGreater(M.brightness_effect(S.hermann_scintillating(), "dog"), 0.02)

    def test_white_needs_normalisation(self):
        self.assertLess(M.brightness_effect(S.white(), "dog"), 0)
        self.assertLess(M.brightness_effect(S.white(), "odog_unnormalised"), 0)

    def test_known_failures(self):
        self.assertLess(M.brightness_effect(S.glare(), "odog"), 0)
        self.assertLess(M.brightness_effect(S.cornsweet(), "odog"), 0)
        self.assertLess(M.brightness_effect(S.kanizsa(), "odog"),
                        M.brightness_effect(S.kanizsa(control="rotated_out"), "odog"))

    def test_resolution_independence(self):
        a, b = (M.brightness_effect(S.white(ppd=p), "odog") for p in (32, 48))
        self.assertLess(abs(a / b - 1), 0.15)


class Form(unittest.TestCase):
    def test_orientation_reads_true_tilt(self):
        for t in (-4, 3):
            self.assertAlmostEqual(M.line_tilt(S.zollner(line_tilt=t, control="no_elements",
                                                         alternate_lines=False)), t, 1)

    def test_blob_size_isolated_disk(self):
        for r in (0.5, 0.7, 0.9):
            s = S.ebbinghaus(r_a=r, r_b=r, control="no_inducers")
            self.assertLess(abs(M.blob_size(s, "a") / (2 * r) - 1), 0.01)

    def test_zollner_versus_fraser_dissociation(self):
        cord, zol = S.morph("fraser_cord_to_zollner", 0), S.zollner()
        self.assertGreater(M.line_tilt(cord), 1)                 # right
        self.assertGreater(M.line_tilt(zol), 1)                  # known failure (people: away)
        self.assertLess(M.orientation_repulsion(0, 30), -1)      # right for Zollner, wrong for cord

    def test_cafe_wall_scale_dependence(self):
        c = S.cafe_wall()
        self.assertGreater(M.line_tilt(c, 0.08, dog=True), 1)
        self.assertLess(M.line_tilt(c, 0.3, dog=True), -1)
        self.assertLess(abs(M.line_tilt(S.cafe_wall(control="checkerboard"), 0.08, dog=True)), 0.2)

    def test_lengths_and_sizes(self):
        self.assertGreater(M.length_effect(S.muller_lyer()), 1)
        self.assertLess(M.length_effect(S.muller_lyer(tilt=-45)), -1)
        self.assertLess(abs(M.length_effect(S.muller_lyer(control="vertical_fins"))), 1e-6)
        self.assertGreater(M.length_effect(S.ponzo()), 1)
        self.assertGreater(M.size_effect(S.ebbinghaus()), 1)

    def test_poggendorff_sign_and_failed_indirect_effect(self):
        self.assertLess(M.poggendorff_offset(S.poggendorff()), 0)
        self.assertLess(M.orientation_repulsion(90, 165), 0)     # known failure: people show attraction


if __name__ == "__main__":
    unittest.main()
