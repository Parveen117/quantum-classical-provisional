import math
from fractions import Fraction
from pathlib import Path
import tempfile
import unittest

from native_relational_qc import relational_quantum_comparison_finite_shot as q


class FiniteShotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive=Path(__file__).with_name("relational_quantum_result.json")
        cls.coef,_=q.native_inputs(cls.archive)
        cls.table=q.thresholds(cls.coef)
        cls.ps={j:{key:float(a)+float(b)*math.sqrt(2) for key,(a,b) in row.items()} for j,row in cls.coef.items()}

    def test_union_bound_and_sqrt_enclosure(self):
        self.assertEqual(q.TAIL_ALPHA*2*len(q.QUERIES)*q.CHECKPOINTS,q.ALPHA)
        self.assertLess(q.SQ_LO*q.SQ_LO,2)
        self.assertGreater(q.SQ_HI*q.SQ_HI,2)

    def test_rational_cutoffs(self):
        # Independent direct rational CDF calculation for all unique models
        # at a short checkpoint, proving both accepted tail boundaries.
        for p0 in {coef for r in self.coef.values() for coef in r.values()}:
            lo,hi=q.enclosure(p0)
            for p,lower in ((lo,True),(hi,False)):
                n=16
                cutoff=q.rational_cutoff(n,p,lower)
                probs=[math.comb(n,k)*p**k*(1-p)**(n-k) for k in range(n+1)]
                mass=sum(probs[:cutoff+1]) if lower else sum(probs[cutoff:])
                self.assertLessEqual(mass,q.TAIL_ALPHA)
                neighbor=mass+(probs[cutoff+1] if lower else probs[cutoff-1]) if (cutoff<n if lower else cutoff>0) else mass
                self.assertGreater(neighbor,q.TAIL_ALPHA)

    def test_deterministic_signals(self):
        counts={"X_all":(8,8),"Y0X":(8,4)}
        accepted=q.candidates(counts,self.table)
        self.assertIn(0,accepted);self.assertNotIn(4,accepted)

    def test_relational_reads_separator(self):
        counts={x:(0,0) for x in q.QUERIES}
        self.assertEqual(q.choose("relational_completion_confidence",counts,(1,7),self.coef,self.ps),"Y0X")

    def test_replay_and_tamper(self):
        item=q.run(self.archive,reps=2,outside_reps=1)
        import json
        item=json.loads(json.dumps(item))
        self.assertTrue(q.verify(self.archive,item))
        item["results"]["in_family"]["balanced_mle"]["32"]["correct"]+=1
        item["certificate_sha256"]=q.sha({k:v for k,v in item.items() if k!="certificate_sha256"})
        self.assertFalse(q.verify(self.archive,item))

    def test_equal_max_copy_budget(self):
        item=q.run(self.archive,reps=1,outside_reps=1)
        for regime in item["results"].values():
            for cap in q.CAPS:
                trials={v[str(cap)]["trials"] for v in regime.values()}
                self.assertEqual(len(trials),1)
                for method,v in regime.items():
                    rec=v[str(cap)]
                    self.assertLessEqual(rec["shots_total"],cap*rec["trials"])
                    self.assertEqual(rec.get("forced",0)+rec.get("admit",0)+rec.get("unresolved",0)+rec.get("conflict",0),rec["trials"])
                    if method=="balanced_mle":
                        self.assertEqual(rec["shots_total"],cap*rec["trials"])

if __name__=="__main__": unittest.main()
