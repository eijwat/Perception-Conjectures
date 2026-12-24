"""The frozen C0028 plan: decision rule, pairing, resuming and analysis, on synthetic numbers only."""
import importlib.util
import itertools
import tempfile
import unittest

import _common
import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("c0028", _common.ROOT / "analysis/designer/C0028/experiment.py")
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)


def fake(means, sd=.1, n=210, sbc=.4, seed=0):
    rng, rows = np.random.default_rng(seed), []
    for s in range(n):
        for h in E.HIDDEN:
            for c in [*E.CONDITIONS, "untrained"]:
                r = {k: rng.normal(0, sd) for k in E.WHITE + E.CHECK}
                r.update({k: rng.normal(sbc, .03) for k in E.SBC})
                r[E.PRIMARY] = rng.normal(means.get(c, 0), sd)
                rows.append(dict(seed=s, hidden=h, condition=c, **r))
    return pd.DataFrame(rows)


class Plan(unittest.TestCase):
    def test_every_combination_has_a_verdict(self):
        seen = set()
        for c in itertools.product(("positive", "zero", "negative", "unclear"), repeat=5):
            v, why = E.decide(dict(zip(E.CONTRASTS, c)))
            seen.add(v)
            self.assertTrue(why)
            if v in ("occlusion needed", "light sufficient"):
                self.assertEqual((c[0], c[4]), ("positive", "positive"))
            self.assertEqual(v == "neither", c[0] in ("zero", "negative"))
        self.assertEqual(seen, {"occlusion needed", "light sufficient", "neither", "inconclusive"})

    def test_verdicts_on_synthetic_data(self):
        for m, want in ((dict(a=.1), "occlusion needed"), (dict(a=.1, light=.1), "light sufficient"),
                        (dict(), "neither"), (dict(a=.1, b=.1), "neither")):
            self.assertEqual(E.analyse_table(fake(m, .05))[0]["verdict"], want, m)
        self.assertEqual(E.analyse_table(fake(dict(b=-.1, light=-.1), .05))[0]["verdict"], "inconclusive")
        self.assertEqual(E.analyse_table(fake(dict(a=.03), .5))[0]["verdict"], "inconclusive")
        self.assertEqual(E.analyse_table(fake(dict(a=.1), .05, sbc=-.2))[0]["verdict"], "inconclusive")

    def test_states(self):
        rng = np.random.default_rng(0)
        self.assertEqual(E.state(rng.normal(0, .05, 200), .05), "zero")
        self.assertEqual(E.state(rng.normal(.02, .02, 200), .05), "zero")      # real but too small
        self.assertEqual(E.state(rng.normal(.1, .1, 200), .05), "positive")
        self.assertEqual(E.state(rng.normal(.02, .4, 50), .05), "unclear")

    def test_holm(self):
        np.testing.assert_allclose(E.holm([.01, .04, .03]), [.03, .06, .06])

    def test_seeds(self):
        self.assertFalse({0, 1, 2, E.THROWAWAY} & set(E.SEEDS + E.RESERVE))
        self.assertEqual((len(E.SEEDS), len(set(E.SEEDS + E.RESERVE))), (210, 230))
        q = pd.DataFrame(dict(seed=[101, 101, 102], r2=[.7, .5, .7]))
        want, bad = E.needed(q)
        self.assertEqual((want[-1], bad), (311, {101}))

    def test_run_is_paired_reproducible_and_resumable(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as e:
            kw = dict(count=200, n_test=60, epochs=1)
            self.assertTrue(E.run_seed(5, d, **kw))
            self.assertFalse(E.run_seed(5, d, **kw))
            E.run_seed(5, e, **kw)
            a, b = (pd.read_csv(f"{x}/illusion_5.csv") for x in (d, e))
            pd.testing.assert_frame_equal(a, b)
            self.assertEqual(len(a), 10)
        for h in E.HIDDEN:
            for p, q in zip(E.O.Net(h, 7).p, E.O.Net(h, 7).p):
                np.testing.assert_array_equal(p, q)


if __name__ == "__main__":
    unittest.main()
