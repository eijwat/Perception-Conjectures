import unittest

import _common  # noqa: F401
import numpy as np

from tools.models import occlusion_scenes as O


class Scenes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = O.make_scenes(0, 1500)

    def test_conditions_differ_only_where_they_should(self):
        s, k = self.s, 300
        im = {c: O.patches(s, c) for c in ("flat", "separate", "shared", "light_only")}
        m = s["M"].reshape(k, -1)
        for c in ("separate", "shared", "light_only"):
            d = im[c][0] != im["flat"][0]
            self.assertFalse(d[k:].any())
            self.assertFalse(d[:k][~m].any())
            self.assertGreater(d[:k][m].mean(), .95)
        np.testing.assert_array_equal(im["separate"][1], im["shared"][1])       # same answers wanted
        np.testing.assert_array_equal(im["light_only"][1], im["flat"][1])

    def test_statistics(self):
        self.assertAlmostEqual(self.s["R1"].mean(), .5, delta=.03)
        self.assertAlmostEqual(O.strips(np.random.default_rng(1), 6000).mean(), .1, delta=.01)
        leaves = np.mean([len(np.unique(a)) for a in self.s["R1"][:200]])
        self.assertTrue(40 <= leaves <= 60, leaves)
        a, b = (O.patches(self.s, c)[0][:300][self.s["M"].reshape(300, -1)] for c in ("separate", "shared"))
        self.assertLess(abs(a.mean() - b.mean()), .03)

    def test_gradient(self):
        X, Y = O.patches(self.s, "flat")
        net = O.Net(4, 0)
        before = np.mean((net.predict(X) - Y) ** 2)
        net.train(X, Y, epochs=15)
        self.assertLess(np.mean((net.predict(X) - Y) ** 2), .8 * before)

    def test_probe_pairs(self):
        for z in (*[O.white_pair(w, h) for w in (2, 3, 4) for h in (2, 4, 6)], O.contrast_pair(), O.checker_pair()):
            self.assertEqual(z[0, O.C, O.C], z[1, O.C, O.C])
        z = O.white_pair(3, 4)[0]                       # patch on a dark bar between light bars
        self.assertEqual((z[O.C, O.C - 3], z[O.C, O.C + 3], z[0, O.C]), (.5, .5, .1))
        self.assertEqual((O.white_pair(3, 4)[0] == .25).sum(), 12)

if __name__ == "__main__":
    unittest.main()
