"""C0028 convolutional replication: figures, decision rule, bookkeeping and analysis, on made-up numbers only."""
import csv
import itertools
import sys
import tempfile
import unittest
from pathlib import Path

import _common
import numpy as np
from scipy.ndimage import uniform_filter

sys.path.insert(0, str(_common.ROOT / "analysis/designer/C0028_conv"))
import analysis as A                                                             # noqa: E402
import core as K                                                                 # noqa: E402
import experiment as E                                                           # noqa: E402
import power as P                                                                # noqa: E402

STATES = ("positive", "zero", "negative", "unclear")


class Plan(unittest.TestCase):
    def test_filter_stand_in_equals_scipy(self):
        z = np.random.default_rng(0).random((5, 28, 28)).astype("f4")
        np.testing.assert_allclose(K._uniform_filter(z, (0, 8, 8)), uniform_filter(z, (0, 8, 8), mode="nearest"), atol=1e-6)

    def test_scenes_keep_the_first_experiments_definition(self):
        X, Y = K.scene_images((7_000_000, 1, 50))
        s = K.O.make_scenes(7_000_001, 50)
        for i, kind in enumerate(K.CONDITIONS.values()):
            x, y = K.O.patches(s, kind)
            np.testing.assert_array_equal(X[i], x.reshape(-1, 20, 20)[:, 1:, 1:])
            np.testing.assert_array_equal(Y[i], y)
        self.assertEqual(X.shape[-1] - sum(k - 1 for k in E.KERNELS), 1)          # one output pixel

    def test_figures_centre_on_the_target_and_strip_widths_were_trained(self):
        for name, pair in E.figures().items():
            self.assertEqual([float(v) for v in pair[:, K.O.C, K.O.C]], [.25, .25], name)
        self.assertTrue(all(1 <= int(f[7]) <= 4 for f in A.WHITE))

    def test_every_combination_has_a_verdict(self):
        seen = {}
        for ab, ln, s in itertools.product(STATES, STATES, ("excluded", "open")):
            v, why = A.decide(ab, ln, s)
            self.assertTrue(why)
            seen.setdefault(v, []).append((ab, ln, s))
        self.assertEqual(set(seen), {"replicated", "architecture-dependent", "undecided"})
        self.assertEqual(seen["replicated"], [("positive", "positive", "excluded")])
        self.assertTrue(all("unclear" not in c[:1] for c in seen["architecture-dependent"]))

    def test_verdicts_on_made_up_data(self):
        rng = np.random.default_rng(3)
        same = (.36,) * 4
        for white, sbc, want in (((-.1, 0, -.1, 0), same, "replicated"),
                                 ((-.1, -.1, -.1, -.1), same, "architecture-dependent"),
                                 ((-.1, 0, -.1, -.1), same, "architecture-dependent"),
                                 ((-.1, -.2, -.1, -.2), same, "architecture-dependent"),
                                 ((-.2, -.1, -.2, -.1), (.36, .18, .36, .18), "undecided"),      # pure shrinkage
                                 ((-.1, 0, -.1, 0), (0, 0, 0, 0), "undecided")):                 # no positive control
            S, T = A.analyse_table(P.fake(rng, white, .05, sbc=sbc))
            self.assertEqual(S["verdict"], want, (white, S["reason_ja"]))
        self.assertEqual(A.analyse_table(P.fake(rng, (-.1, 0, -.1, 0), .9))[0]["verdict"], "undecided")

    def test_shrinkage_check(self):
        rng = np.random.default_rng(4)
        S = A.analyse_table(P.fake(rng, (-.2, -.1, -.2, -.1), .03, sbc=(.36, .18, .36, .18)))[0]
        self.assertAlmostEqual(S["shrinkage"]["left"]["a-b"]["factor"], .5, delta=.03)
        self.assertEqual(S["shrinkage"]["uniform"], "open")
        self.assertEqual(S["shrinkage"]["figures_beyond_any_shrinkage"]["a-b"], [])
        S = A.analyse_table(P.fake(rng, (.03, .13, .03, .13), .03))[0]
        self.assertEqual(len(S["shrinkage"]["figures_beyond_any_shrinkage"]["a-b"]), 9)
        self.assertEqual(S["absolute_direction"]["a"]["state"], "positive")

    def test_shrinkage_interval_covers(self):
        rng, hit = np.random.default_rng(5), 0
        for _ in range(60):
            D = P.fake(rng, (-.2, -.1, -.2, -.1), .1, sbc=(.36, .18, .36, .18))
            v = A.analyse_table(D)[0]["shrinkage"]["left"]["a-b"]["interval"]
            hit += v[1] < 0 < v[2]
        self.assertGreaterEqual(hit, 54)

    def test_reserve_seeds_and_failures(self):
        rows = [dict(seed=s, r2=.9) for s in E.SEEDS]
        self.assertEqual(E.wanted(rows), (E.SEEDS, E.groups(E.SEEDS)))
        rows[5]["r2"], rows[17]["r2"] = .1, float("nan")
        use, need = E.wanted(rows)
        self.assertEqual((len(use), len(need)), (len(E.SEEDS), len(E.groups(E.SEEDS)) + 1))
        rows += [dict(seed=s, r2=.9 if s != E.RESERVE[0] else 0) for s in E.RESERVE[:10]]
        use = E.wanted(rows)[0]
        self.assertEqual(use[-2:], E.RESERVE[1:3])
        self.assertFalse(set(E.failed(rows)) & set(use))

    def test_seeds_do_not_overlap_with_earlier_work(self):
        new = set(E.SEEDS) | set(E.RESERVE)
        self.assertEqual(len(new), len(E.SEEDS) + len(E.RESERVE))
        self.assertFalse(new & (set(range(0, 331)) | {99999} | set(E.THROWAWAY) | set(range(900001, 900005))))

    def test_quality_file_holds_no_illusion_value(self):
        with tempfile.TemporaryDirectory() as d:
            E.save(Path(d) / "quality_1.csv", [dict(seed=1, condition="a", r2=.9, train_r2=.9)])
            self.assertEqual(E.read_quality(d)[0]["r2"], .9)
            with open(Path(d) / "quality_1.csv") as f:
                self.assertFalse(set(next(csv.reader(f))) & set(E.figures()))


if __name__ == "__main__":
    unittest.main()
