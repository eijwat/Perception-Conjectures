import unittest

import _common  # noqa: F401
import numpy as np

from tools.power_corr import analyse, decision_power, draw


class Corr(unittest.TestCase):
    def test_unbiased_with_covering_intervals(self):
        r = decision_power(200, .4, .1, [.4, .5, .6, .7], .6, nsim=600)
        self.assertAlmostEqual(r["mean"], .3, delta=.02)
        self.assertAlmostEqual(r["coverage"], .95, delta=.03)

    def test_estimate_matches_plain_correlations(self):
        X = draw(np.random.default_rng(0), 1, 80, 3, .5, .1, .6, .6)
        d = X[0].reshape(80, -1)
        R = np.corrcoef(d.T)                 # order: day1 c1, day1 c2, day2 c1, day2 c2
        num = den = 0
        for i in range(3):
            for j in range(i + 1, 3):
                num += (R[i, 6 + j] + R[6 + i, j]) / 2
                den += np.sqrt(R[i, 6 + i] * R[j, 6 + j])
        self.assertAlmostEqual(analyse(X)[0][0, 0], num / den, 6)

    def test_shared_bad_day_does_not_create_correlation(self):
        r = decision_power(300, 0., 0., .5, .5, state=.5, nsim=200)
        self.assertLess(abs(r["mean"]), .02)

    def test_more_people_help(self):
        a, b = (decision_power(n, .35, .1, .35, .5, nsim=300)["adopt"] for n in (120, 300))
        self.assertGreater(b, a + .15)


if __name__ == "__main__":
    unittest.main()
