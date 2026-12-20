import copy
import unittest

from native_relational_qc import relational_quantum_calculator as q


class RelationalQuantumControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sigs = {j: q.predicted_signature(j) for j in q.PHASES}

    def test_reference_exact_native(self):
        for j in q.PHASES:
            self.assertEqual(q.native_signature(2, j)[0], self.sigs[j])

    def test_phase_blind(self):
        self.assertEqual(q.partitions(self.sigs, q.PHASES, q.NO_PHASE), [list(q.PHASES)])

    def test_complementary(self):
        evidence = [("X_all", q.COS[1])]
        self.assertEqual(q.compatible(self.sigs, evidence), (1, 7))
        self.assertEqual(q.claim((1, 7), 1), "neither")
        evidence.append(("Y0X", q.SIN[1]))
        self.assertEqual(q.compatible(self.sigs, evidence), (1,))
        self.assertEqual(q.claim((1,), 1), "support_only")
        self.assertEqual(q.claim((1,), 7), "refute_only")

    def test_joint_impossibility(self):
        impossible = [("X_all", q.exact(1)), ("Y0X", q.exact(1))]
        self.assertEqual(q.compatible(self.sigs, impossible), ())
        self.assertEqual(q.claim((), 1), "conflict")

    def test_conflicting_repeat(self):
        impossible = [("X_all", q.exact(1)), ("X_all", q.exact(-1))]
        self.assertEqual(q.compatible(self.sigs, impossible), ())

    def test_minimum(self):
        result = q.minimum_separators(self.sigs)
        self.assertEqual(result["minimum"], 2)
        self.assertEqual(result["sets"], [["X_all", "Y0X"], ["X_all", "Y1X"]])
        self.assertTrue(all(not r["separates"] for r in result["witnesses"]
                            if len(r["ids"]) < 2))

    def test_adaptive_counts(self):
        traces = [q.adaptive_trace(self.sigs, j, ("X_all",)) for j in q.PHASES]
        self.assertEqual(sum(t["query_count"] for t in traces), 14)
        self.assertTrue(all(t["final_phase_claim"] == "support_only" for t in traces))
        self.assertIsNone(q.choose_next(self.sigs, (1,)))

    def test_guard_unknown(self):
        with self.assertRaises(ValueError):
            q.compatible(self.sigs, [("unregistered", q.exact(1))])
        with self.assertRaises(ValueError):
            q.request(2057, 1)

    def test_integrity_and_semantic_replay(self):
        result = q.run((2,))
        self.assertTrue(q.verify(result))
        altered = copy.deepcopy(result)
        altered["experiments"][0]["adaptive_query_count"] = 13
        self.assertFalse(q.verify(altered))
        altered["certificate_sha256"] = q.sha({k: v for k, v in altered.items()
                                                if k != "certificate_sha256"})
        self.assertFalse(q.verify(altered))


if __name__ == "__main__":
    unittest.main()
