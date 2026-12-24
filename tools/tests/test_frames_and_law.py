import unittest

import _common  # noqa: F401
import numpy as np

from tools import stimuli as S
from tools.power_closure import MARGIN, claim_power, closure_power, simulate
from tools.power_ratio import fit, law_power, simulate as sim_law, total_repulsion


class Frames(unittest.TestCase):
    def test_controls_keep_target_and_near_surround(self):
        for g in (S.three_illumination, S.three_layers):
            a, b = g(), g(control="one_frame")
            X, Y = np.meshgrid((np.arange(480) - 239.5) / 40, (199.5 - np.arange(400)) / 40)
            for x, y in a.geometry["points"]:
                m = np.hypot(X - x, Y - y) < 1.0
                np.testing.assert_array_equal(a.image[m], b.image[m])
            self.assertGreater(np.abs(a.image - b.image).mean(), .05)

    def test_targets_equidistant_from_fixation(self):
        for g in (S.three_illumination, S.three_layers, S.three_penrose):
            p = np.array(g().geometry["points"])
            p = p - p.mean(0)
            r = np.hypot(*p.T)
            self.assertLess(np.ptp(r), 1e-9)

    def test_motion_mean_direction_and_jitter(self):
        g = S.two_motions(jitter=(0, 20), n_frames=2).geometry
        for k, want in enumerate((75, 105)):
            v = g["velocities"][g["field"] == k]
            a = np.degrees(np.arctan2(v[:, 1], v[:, 0]))
            self.assertAlmostEqual(np.degrees(np.arctan2(*v.mean(0)[::-1])), want, 6)
            self.assertAlmostEqual(a.std(), (0, 20)[k], delta=3)

    def test_movie_in_colour_can_be_checked(self):
        self.assertIn("flashes_per_s", S.safety_check(S.two_motions(n_frames=12)))


class Closure(unittest.TestCase):
    def test_one_value_per_place_gives_zero_despite_calibration_error(self):
        s, ca = simulate(np.random.default_rng(0), 300, 100, 400, 0, sd_between=0, calibration=.3)
        self.assertLess(abs(s.mean()), .01)
        self.assertLess(s.std(), ca.std())

    def test_error_rates(self):
        self.assertAlmostEqual(closure_power(60, 100, 0)["excludes_zero"], .05, delta=.02)
        self.assertLess(closure_power(60, 100, MARGIN)["absent"], .05)
        self.assertLess(claim_power(100, 200, (0, 0, 0))["supported"], .03)
        self.assertGreater(claim_power(100, 200, (.2, .2, .2))["supported"], .95)


class Law(unittest.TestCase):
    def test_noise_free_recovery(self):
        for p in (0., 1., 2.):
            b, s, se = sim_law(np.random.default_rng(0), 12, 10 ** 7, p=p)
            self.assertAlmostEqual(fit(b, s, se, boot=5)[0], p, delta=.11)

    def test_repulsion_equation(self):
        x = total_repulsion(2, 3, 2.5)
        self.assertAlmostEqual(x, 3, 6)

    def test_separates_law_from_unrelated(self):
        self.assertGreater(law_power(24, 120, nsim=20)["above_1"], .9)
        self.assertGreater(law_power(24, 120, nsim=20, p=0.)["below_1"], .9)


if __name__ == "__main__":
    unittest.main()
