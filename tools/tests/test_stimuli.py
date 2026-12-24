import json
import unittest

import _common  # noqa: F401
import numpy as np

from tools import stimuli as S

SMALL = {"structure_from_motion": dict(n_frames=4, n_dots=60)}


class Everything(unittest.TestCase):
    def test_all_generators_and_controls(self):
        for name, g in S.REGISTRY.items():
            for c in [None, *g.controls]:
                with self.subTest(name=name, control=c):
                    kw = dict(SMALL.get(name, {}))
                    if g.controls:
                        kw["control"] = c
                    s = S.make(name, **kw)
                    self.assertTrue(np.isfinite(s.image).all())
                    self.assertTrue(s.image.min() >= 0 and s.image.max() <= 1)
                    again = S.from_record(json.dumps(s.record()))
                    np.testing.assert_array_equal(s.image, again.image)

    def test_controls_change_the_image(self):
        for name, g in S.REGISTRY.items():
            kw = SMALL.get(name, {})
            for c in g.controls:
                self.assertFalse(np.array_equal(S.make(name, **kw).image, S.make(name, control=c, **kw).image),
                                 (name, c))

    def test_targets_are_physically_identical(self):
        n = 0
        for name, g in S.REGISTRY.items():
            for c in [None, *g.controls]:
                s = S.make(name, control=c, **SMALL.get(name, {}))
                if "mask_a" not in s.geometry:
                    continue
                n += 1
                a, b = s.image[s.geometry["mask_a"]], s.image[s.geometry["mask_b"]]
                self.assertGreater(len(a), 20)
                tol = 0.01 if name == "cornsweet" else 1e-9   # exponential tail
                self.assertLess(np.abs(a.mean(0) - b.mean(0)).max(), tol, (name, c))
                if name != "cornsweet":
                    self.assertLess(np.ptp(np.concatenate([a, b]), axis=0).max(), 1e-9, (name, c))
        self.assertGreater(n, 15)

    def test_bad_control_name(self):
        with self.assertRaises(ValueError):
            S.white(control="nonsense")


class Geometry(unittest.TestCase):
    def test_shaft_lengths(self):
        s = S.muller_lyer(shaft_a=5.0, shaft_b=4.0, control="no_fins")
        ink = (1 - s.image).sum(1) / s.ppd
        H = len(ink)
        self.assertAlmostEqual(ink[:H // 2].max(), 5.0, 2)
        self.assertAlmostEqual(ink[H // 2:].max(), 4.0, 2)

    def test_fin_ink_equal(self):
        s = S.muller_lyer()
        ink = 1 - s.image
        H = len(ink)
        self.assertLess(abs(ink[:H // 2].sum() / ink[H // 2:].sum() - 1), 0.02)

    def test_disk_area(self):
        s = S.ebbinghaus(r_a=0.7, r_b=0.9, control="no_inducers")
        ink = (1 - s.image) / s.ppd ** 2
        W = ink.shape[1]
        self.assertAlmostEqual(ink[:, :W // 2].sum(), np.pi * .49, 2)
        self.assertAlmostEqual(ink[:, W // 2:].sum(), np.pi * .81, 2)

    def test_poggendorff_is_collinear(self):
        g = S.poggendorff(angle=35).geometry
        d = np.subtract(g["right_end"], g["left_end"])
        self.assertAlmostEqual(np.degrees(np.arctan2(d[0], d[1])), 35, 6)

    def test_fraser_rings_are_circles(self):
        # 36 alternating elements: a quarter turn = 9 elements = exact contrast reversal
        z = S.fraser_spiral().image - 0.5
        self.assertLess(np.abs(np.rot90(z) + z).mean() / np.abs(z).mean(), 0.03)
        z = S.fraser_spiral(pitch=3).image - 0.5
        self.assertGreater(np.abs(np.rot90(z) + z).mean() / np.abs(z).mean(), 0.03)

    def test_cafe_wall_rows(self):
        s = S.cafe_wall(control="checkerboard")
        H = s.image.shape[0]
        rows = [s.image[int(H / 2 - y * s.ppd)] for y in (0.54, -0.54)]
        self.assertLess(np.abs(rows[0] + rows[1] - 1).mean(), 0.02)
        self.assertEqual([l["lower_shift"] for l in S.cafe_wall().geometry["lines"]][:3], [.5, -.5, .5])

    def test_drift_luminance_order(self):
        s = S.peripheral_drift(layout="strip")
        row = s.image[s.image.shape[0] // 2]
        x0 = len(row) // 2
        step = 1.2 / 4 * s.ppd
        got = [row[int(x0 + (k + .5) * step)] for k in range(4)]
        self.assertTrue(got[0] < got[1] < got[3] < got[2], got)    # black, dark grey, white, light grey

    def test_kanizsa_support_ratio(self):
        g = S.kanizsa(side=4, support=0.4).geometry
        self.assertAlmostEqual(2 * g["inducer_r"] / 4, 0.4)


class Movies(unittest.TestCase):
    def test_flash_alignment(self):
        s = S.flash_lag()
        f = s.image[len(s.image) // 2]
        H, W = f.shape
        c = [np.average(np.arange(W), weights=p.sum(0) - p.sum(0).min()) for p in (f[:H // 2], f[H // 2:])]
        self.assertAlmostEqual(c[0], c[1], 6)

    def test_cylinder_speed_profile(self):
        s = S.structure_from_motion(n_frames=3, n_dots=300, speed=60)
        x = s.geometry["dot_x"]
        v = x[2] - x[0]
        w = np.deg2rad(60) / s.fps
        want = 2 * np.sin(w) * np.sqrt(9 - x[1] ** 2)
        np.testing.assert_allclose(np.abs(v), want, atol=1e-6)
        self.assertTrue((v > 0).any() and (v < 0).any())

    def test_ouchi_moves_rigidly(self):
        d = 2 / 40
        s = S.ouchi(path=((0, 0), (d, 0)))
        np.testing.assert_allclose(s.image[1][:, 2:], s.image[0][:, :-2], atol=1e-9)


class Morphs(unittest.TestCase):
    def test_ends_and_continuity(self):
        for name, (gen, p0, p1) in S.MORPHS.items():
            with self.subTest(name=name):
                np.testing.assert_array_equal(S.morph(name, 0).image, S.make(gen, **p0).image)
                np.testing.assert_allclose(S.morph(name, 1).image, S.make(gen, **p1).image, atol=1e-9)
                near = np.abs(S.morph(name, .305).image - S.morph(name, .3).image).mean()
                far = np.abs(S.morph(name, .8).image - S.morph(name, .3).image).mean()
                self.assertGreater(far, 0)
                self.assertLess(near, 0.25 * far)


class Safety(unittest.TestCase):
    def test_flicker(self):
        r = S.safety_check(S.drifting_grating(tf=10, duration=1, control="counterphase"))
        self.assertAlmostEqual(r["flashes_per_s"], 10, delta=1)
        self.assertTrue(any("flash" in w for w in r["warnings"]))
        r = S.safety_check(S.drifting_grating(tf=2, duration=1, control="counterphase"))
        self.assertLessEqual(r["flashes_per_s"], 3)
        r = S.safety_check(S.drifting_grating(tf=10, duration=0.2))
        self.assertTrue(any("repeated" in w for w in r["warnings"]))

    def test_stripes(self):
        self.assertTrue(S.safety_check(S.white(period=0.33, n_cycles=30))["warnings"])
        self.assertFalse(S.safety_check(S.muller_lyer())["warnings"])


if __name__ == "__main__":
    unittest.main()
