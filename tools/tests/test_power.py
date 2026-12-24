import unittest

import _common  # noqa: F401
import numpy as np
from scipy.stats import nct, norm, t as tdist

from tools.power import find_n, fit_pse, power


def analytic(n, d):
    return 1 - nct.cdf(tdist.ppf(.975, n - 1), n - 1, d * np.sqrt(n))


class Power(unittest.TestCase):
    def test_adjustment_matches_noncentral_t(self):
        # contrast noise: sd_between^2 + 2 * sd_trial^2 / trials
        for n, eff in ((12, .8), (30, .5), (60, .3)):
            d = eff / np.sqrt(.7 ** 2 + 2 * 1.0 / 10)
            p, _ = power(n, eff, .7, trials=10, sd_trial=1.0, nsim=20000)
            self.assertAlmostEqual(p, analytic(n, d), delta=.012)

    def test_false_positive_rate(self):
        for kw in (dict(task="adjustment"), dict(task="2afc", trials=70),
                   dict(task="2afc", trials=70, design="interaction")):
            p, _ = power(20, 0.0, .5, nsim=4000, **kw)
            self.assertAlmostEqual(p, .05, delta=.013, msg=str(kw))
        p, _ = power(20, 0.0, 1.0, design="correlation", trials=40, nsim=8000)
        self.assertAlmostEqual(p, .05, delta=.01)

    def test_equivalence_error_at_the_margin(self):
        p, _ = power(30, .5, 1.0, design="equivalence", margin=.5, nsim=20000, sd_trial=.5)
        self.assertLess(p, .06)
        self.assertGreater(power(60, 0, .5, design="equivalence", margin=.5, sd_trial=.5)[0], .9)

    def test_pse_fit_unbiased_and_efficient(self):
        rng = np.random.default_rng(1)
        lev, n, mu, sg = np.linspace(-2.5, 2.5, 7), 20, .4, 1.0
        p = .01 + .98 * norm.cdf((lev - mu) / sg)
        e = fit_pse(rng.binomial(n, p, (4000, 7)), n, lev)
        self.assertAlmostEqual(e.mean(), mu, delta=.015)
        info = (n * (.98 * norm.pdf((lev - mu) / sg) / sg) ** 2 / (p * (1 - p))).sum()
        self.assertLess(abs(e.std() * np.sqrt(info) - 1), .1)

    def test_monotone_and_find_n(self):
        a, b = (power(20, .5, .8, task="2afc", trials=t, nsim=1500)[0] for t in (28, 140))
        self.assertGreater(b, a)
        n = find_n(.9, effect=.5, sd_between=1.0, sd_trial=0.0, nsim=8000)
        exact = next(k for k in range(5, 200) if analytic(k, .5) >= .9)
        self.assertLessEqual(abs(n - exact), 2)

    def test_measurement_noise_weakens_correlation(self):
        few, many = (power(40, .5, 1.0, design="correlation", trials=t, sd_trial=3)[0] for t in (4, 100))
        self.assertGreater(many, few + .2)


if __name__ == "__main__":
    unittest.main()
