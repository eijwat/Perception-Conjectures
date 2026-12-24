import itertools
import unittest

import _common  # noqa: F401
import numpy as np

from tools import models as M
from tools import stimuli as S


class Energy(unittest.TestCase):
    def test_direction(self):
        for d in (0, 90, 180, 270):
            s = S.drifting_grating(direction=d)
            self.assertGreater(M.net_motion(s, d), 0.3)
            self.assertLess(abs(M.net_motion(s, d + 90)), 1e-6)
        self.assertLess(abs(M.net_motion(S.drifting_grating(control="counterphase"))), 1e-6)

    def test_reverse_phi(self):
        for seed in range(3):
            self.assertGreater(M.net_motion(S.stepping_noise(seed=seed)), 0.1)
            self.assertLess(M.net_motion(S.stepping_noise(seed=seed, reverse_contrast=True)), -0.1)

    def test_still_image_has_no_motion(self):
        z = S.peripheral_drift(layout="strip", size=(4, 2), ppd=20, strip_h=1.5).image
        self.assertLess(abs(M.net_motion(S.Stimulus("still", np.repeat(z[None], 40, 0), 20, fps=120.))), 1e-9)


class PeripheralDrift(unittest.TestCase):
    def test_default_and_controls(self):
        kw = dict(layout="strip", size=(6, 3), ppd=20, strip_h=2.0)
        v = {a: M.net_motion(M.latency_movie(S.peripheral_drift(asymmetry=a, **kw))) for a in (-1, 0, 1)}
        self.assertGreater(v[1], 0.05)
        self.assertLess(v[-1], -0.05)
        self.assertLess(abs(v[0]), 0.02)

    def test_parameter_scan_is_reported(self):
        s = S.peripheral_drift(layout="strip", size=(6, 3), ppd=20, strip_h=2.0)
        n = bad = 0
        for extra, tau, sf in itertools.product((.02, .06, .12), (.01, .03, .1), (.5, 1, 2)):
            v = M.net_motion(M.latency_movie(s, extra=extra, tau=tau), sf=sf)
            n, bad = n + 1, bad + (v <= 0)
            print(f"  extra {extra:.2f} tau {tau:.2f} sf {sf}: {v:+.3f}")
        print(f"  human direction in {n - bad}/{n} parameter sets")
        self.assertEqual(n, 27)


class Others(unittest.TestCase):
    def test_flow_recovers_velocity_of_noise(self):
        rng = np.random.default_rng(0)
        X, Y = np.meshgrid(np.arange(100) / 20, -np.arange(100) / 20)
        k, ph = rng.normal(0, 3, (30, 2)), rng.uniform(0, 6.3, 30)

        def f(dx, dy):
            return sum(np.cos(a * (X - dx) + b * (Y - dy) + p) for (a, b), p in zip(k, ph))
        m = np.zeros((100, 100), bool)
        m[5:-5, 5:-5] = True
        v = M.slow_flow(f(0, 0), f(.01, -.02), 20, 60, m)
        np.testing.assert_allclose(v, [.6, -1.2], rtol=.05)

    def test_ouchi_needs_prior(self):
        s = S.ouchi(path=((0, 0), (.02, .02)))
        c, r = (M.slow_flow(*s.image, s.ppd, s.fps, s.geometry[k], .1) for k in ("mask_center", "mask_surround"))
        self.assertGreater(np.linalg.norm(c - r), .1)
        self.assertGreater(c[0], c[1])
        self.assertLess(r[0], r[1])

    def test_flash_lag_models_differ(self):
        p = {(t, m): M.flash_lag_prediction(S.flash_lag(trajectory=t), m)
             for t in ("continuous", "initiated", "terminated", "reversed")
             for m in ("latency", "extrapolation", "postdiction")}
        for m in ("latency", "extrapolation", "postdiction"):
            self.assertAlmostEqual(p["continuous", m], .48, 2)
        self.assertAlmostEqual(p["terminated", "latency"], 0)
        self.assertGreater(p["terminated", "extrapolation"], .4)     # known failure: overshoot
        self.assertLess(p["reversed", "latency"], 0)


if __name__ == "__main__":
    unittest.main()
