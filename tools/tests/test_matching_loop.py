import unittest

import _common  # noqa: F401
import numpy as np

from tools import models as M
from tools.models.matching_loop import (AnchoringObserver, FilterObserver, RelationalObserver, cycle_sum, loop)
from tools.stimuli import Canvas

PPD = 16


def scene():
    c = Canvas((10, 6), PPD, .35)
    for x, l in ((-2, .06), (0, .35), (2, .95)):
        c.rect(x, 0, 2, 4, l)
    return c.img, [c.rect_mask(x, 0, 1.4, 1.4).astype(float) for x in (-2, 0, 2)]


class Loop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base, cls.P = scene()
        cls.o = FilterObserver(cls.base, cls.P, PPD, "odog")

    def test_shortcut_equals_full_model(self):
        L = np.array([.2, .3, .5])
        img = self.base * (1 - sum(self.P)) + sum(l * p for l, p in zip(L, self.P))
        full = M.odog(img, PPD)
        np.testing.assert_allclose(self.o.values(L), [full[p > .5].mean() for p in self.P], rtol=1e-5)

    def test_first_round_can_miss_but_second_closes(self):
        r = np.array([loop(self.o, s, n_loops=3)[0] for s in ((.15, .4, .4), (.4, .15, .15), (.25, .25, .25))])
        self.assertGreater(np.abs(r[:, 0]).max(), 1e-3)
        self.assertLess(np.abs(r[:, 1]).max(), 1e-4)

    def test_fixed_image_sum_is_zero(self):
        for s in ((.15, .4, .2), (.3, .2, .5)):
            self.assertLess(abs(cycle_sum(self.o, s)), 1e-10)

    def test_anchoring(self):
        a = AnchoringObserver([(.06,), (.35,), (.95,)], background=(.35,))
        self.assertLess(abs(loop(a, (.15, .3, .4))[0][0]), 1e-9)

    def test_relational_observer_never_settles_and_reverses(self):
        r = RelationalObserver(self.o, .05)
        f, b = loop(r, (.25,) * 3, n_loops=5)[0], loop(r, (.25,) * 3, (0, 2, 1), 5)[0]
        self.assertGreater(abs(f[-1]), 1e-3)
        self.assertLess(f[-1] * b[-1], 0)
        self.assertAlmostEqual(abs(cycle_sum(r, (.2, .3, .4))), .15, 6)


if __name__ == "__main__":
    unittest.main()
