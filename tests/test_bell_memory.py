from fractions import Fraction
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from native_relational_qc import bell_memory as bm


class BellMemoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packet = bm.verify()

    def test_order_ambiguous_under_zz(self):
        rows = self.packet["signatures"]
        self.assertEqual(rows["hs"][-1], rows["sh"][-1])
        self.assertEqual(self.packet["hs_sh_differences"]["XZ"], [0, 1])
        self.assertEqual(self.packet["distinct_ZZ_means"], 3)

    def test_bank_and_budget(self):
        p = self.packet
        self.assertEqual(len(p["signatures"]), 24)
        self.assertEqual(len(p["minimum_fixed_example"]), 6)
        self.assertEqual((p["adaptive_worst"], p["adaptive_total"]), (5, 84))
        self.assertEqual((p["conventional_scan_worst"], p["conventional_scan_total"]), (5, 84))
        self.assertEqual(p["future_ZZ_controls"], 216)
        self.assertEqual(p["seam"]["complementary_term"], 1)

    def test_exact_outer_enclosures(self):
        for target, row in self.packet["signatures"].items():
            def acquire(p):
                x = row[bm.PROBES.index(p)]
                return x-Fraction(1, 3), x+Fraction(1, 3)
            verdict, name, _ = bm.diagnose(self.packet["policy"], acquire)
            self.assertEqual((verdict, name), ("conditional", target))

    def test_unresolved_and_inconsistent(self):
        policy = self.packet["policy"]
        self.assertEqual(bm.diagnose(policy, lambda p: (-1, 1))[:2], ("ambiguous", None))
        self.assertEqual(bm.diagnose(policy, lambda p: (0, 0))[:2], ("inconsistent", None))
        for invalid in ((1, 0), (0.0, 1.0), (False, 1)):
            with self.assertRaises(ValueError):
                bm.diagnose(policy, lambda p: invalid)

    def test_colliding_hypotheses_refused(self):
        rows = {"a": bm.SEED, "b": bm.SEED}
        for solver in (bm.decision_tree, bm.fixed_bank):
            with self.assertRaisesRegex(ValueError, "indistinguishable"):
                solver(rows)

    def test_tampered_policy(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/"bad.json"
            altered = dict(self.packet, adaptive_worst=0)
            path.write_text(json.dumps(altered), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "certificate mismatch"):
                bm.verify(path)
