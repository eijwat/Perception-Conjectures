"""SC01: arc names, the decision table and the analysis, on made-up numbers only.  .venv/bin/python analysis/designer/SC01/test_plan.py"""
import itertools
import unittest

import numpy as np
import pandas as pd

import analysis as A
import experiment as E

KEYS = ("O grey", "O over", "O side", "T grey", "T over", "T side")


def fake(o, t, n=56, sd=.03, tint=(0, 0, 0), seed=0, common=0.):
    """o, t: functions (squares' chroma m, background chroma g) -> chroma of the arc, all as complex numbers."""
    r, rows = np.random.default_rng(seed), []
    B = np.stack([A.E1, A.E2])
    for s in range(n):
        hue = r.uniform(0, 360)
        u = np.exp(1j * np.deg2rad(hue))
        for c, (m, g) in dict(base=(0, 0), grey=(.3, 0), over=(.3, .5), plus90=(.3, .3j), minus90=(.3, -.3j)).items():
            for seq in ("ccw", "cw", "still_ccw", "still_cw"):
                for arc, f in (("O", o), ("T", t)):
                    z = (0 if "still" in seq else f(m, g) * u) + common * (r.normal() * 0 + 1) * g * u + complex(*r.normal(0, sd, 2))
                    rgb = .4 + np.array([z.real, z.imag]) @ B + np.array(tint)
                    rows.append([s, hue, c, 800, "black", seq, A.ARCS["black"][arc], *rgb, *rgb])
                    rows.append([s, hue, c, 800, "white", seq, A.ARCS["white"][arc], *rgb, *rgb])
    return pd.DataFrame(rows, columns="seed hue condition step kind seq arc R G B R0 G0 B0".split())


class Plan(unittest.TestCase):
    def verdict(self, o, t, **k):
        return A.analyse_table(fake(o, t, **k))[0]["verdict"]

    def test_each_theory_gives_its_verdict(self):
        same = lambda m, g: .8 * m
        self.assertEqual(self.verdict(same, lambda m, g: -.4 * m), "opponent")
        self.assertEqual(self.verdict(same, lambda m, g: .4 * g), "background")
        self.assertEqual(self.verdict(lambda m, g: .8 * (m - g), lambda m, g: .6 * (g - m)), "deviation")
        self.assertEqual(self.verdict(same, lambda m, g: .5 * g - .3 * m), "mixture")

    def test_results_that_fit_no_theory(self):
        same = lambda m, g: .8 * m
        self.assertEqual(self.verdict(same, lambda m, g: .5 * m), "none fits")                  # squares' colour on both
        self.assertEqual(self.verdict(same, lambda m, g: 0), "none fits")                       # nothing on T
        self.assertEqual(self.verdict(lambda m, g: .8 * m * (g == 0), lambda m, g: -.5 * m * (g == 0)), "none fits")
        self.assertEqual(self.verdict(lambda m, g: 0, lambda m, g: 0, tint=(-.05, -.05, .15)), "undecided")   # only a blue tint
        self.assertEqual(self.verdict(same, lambda m, g: -.4 * m, sd=1.), "undecided")

    def test_tint_and_background_wash_are_removed(self):
        S = A.analyse_table(fake(lambda m, g: .8 * m, lambda m, g: -.4 * m, tint=(-.05, -.05, .15), common=.4))[0]
        self.assertEqual(S["verdict"], "opponent")
        self.assertGreater(-S["tint_of_grey_networks"]["O"]["green_minus_blue"][0], .1)
        self.assertNotEqual(S["verdict_of_other_versions"]["black, still kept, base removed, after the cut"], "opponent")

    def test_every_combination_has_one_verdict(self):
        seen = {}
        for c in itertools.product("+-0?", repeat=6):
            v, why = A.decide(dict(zip(KEYS, c)))
            self.assertTrue(why)
            seen.setdefault(v, []).append(c)
        self.assertEqual(set(seen), {"opponent", "background", "deviation", "mixture", "none fits", "undecided"})
        for name, want in (("opponent", ("+", "+", "-", "-", "0")), ("background", ("+", "+", "0", "+", "+")), ("deviation", ("+", "-", "-", "+", "+")), ("mixture", ("+", "+", "-", "+", "+"))):
            self.assertEqual({(c[0], c[1], c[3], c[4], c[5]) for c in seen[name]}, {want})
        for c in seen["none fits"]:
            self.assertNotIn("?", (c[0], c[1], c[4]))

    def test_seeds_and_reserve(self):
        rows = [dict(seed=s, step=E.STEPS, skill=.6) for s in E.SEEDS]
        self.assertEqual(E.wanted(rows), (E.SEEDS, E.groups(E.SEEDS)))
        rows[3]["skill"] = float("nan")
        use, need = E.wanted(rows)
        self.assertEqual((len(use), len(need)), (len(E.SEEDS), len(E.groups(E.SEEDS)) + 1))
        self.assertFalse(set(E.SEEDS + E.RESERVE) & set(E.THROWAWAY))


if __name__ == "__main__":
    unittest.main()
