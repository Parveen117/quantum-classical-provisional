import copy
from fractions import Fraction
from math import comb
from pathlib import Path
import random
import unittest
try:
    from native_relational_qc import model_adequacy_quantum_experiment as a
except ImportError:
    import model_adequacy_quantum_experiment as a

class ModelAdequacyControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive=Path(__file__).with_name("relational_quantum_result.json")
        cls.coef,_=a.prior.native_inputs(cls.archive)
        cls.table=a.validation_table(cls.coef)
    def test_exact_validation_boundary_tails(self):
        n=a.VALIDATION_PER_QUERY
        for j in a.prior.PHASES:
            for q in a.prior.QUERIES:
                lo,hi=a.prior.enclosure(self.coef[j][q]); kmin,kmax=self.table[j,q]
                if hi-a.TAU>=0:
                    p=hi-a.TAU
                    mass=sum(comb(n,k)*p**k*(1-p)**(n-k) for k in range(kmin,n+1))
                    self.assertLessEqual(mass,a.ALPHA)
                    if kmin>0:
                        k=kmin-1;self.assertGreater(mass+comb(n,k)*p**k*(1-p)**(n-k),a.ALPHA)
                if lo+a.TAU<=1:
                    p=lo+a.TAU
                    mass=sum(comb(n,k)*p**k*(1-p)**(n-k) for k in range(kmax+1))
                    self.assertLessEqual(mass,a.ALPHA)
                    if kmax<n:
                        k=kmax+1;self.assertGreater(mass+comb(n,k)*p**k*(1-p)**(n-k),a.ALPHA)
    def test_explicit_expected_and_conflict(self):
        self.assertTrue(a.validation_pass(0,{"X_all":96,"Y0X":48},self.table))
        self.assertFalse(a.validation_pass(0,{"X_all":48,"Y0X":48},self.table))
        self.assertFalse(a.validation_pass(0,{"X_all":96,"Y0X":72},self.table))
    def test_geometry_certificate(self):
        self.assertLess((2+a.prior.SQ_HI)/4,Fraction(7,8))
        self.assertLess(Fraction(7,8),Fraction(15,16)**2)
        self.assertEqual(2*a.TAU**2,Fraction(1,32))
        self.assertGreater(Fraction(1,4),2*a.TAU**2)
    def test_same_budget_and_stream_reproducibility(self):
        self.assertEqual(a.DISCOVERY+2*a.VALIDATION_PER_QUERY,a.CAP)
        self.assertEqual(a.simulate(random.Random(5),.5,.5),a.simulate(random.Random(5),.5,.5))
        r=a.run(self.archive,2,1)
        for regime in r["results"].values():
            for record in regime.values():self.assertLessEqual(record["shots_total"],a.CAP*record["trials"])
    def test_full_result_integrity(self):
        r=a.run(self.archive,2,1)
        self.assertTrue(a.verify(self.archive,r))
        b=copy.deepcopy(r);b["results"]["in_family"]["relational_early_validate"]["admit"]+=1
        self.assertFalse(a.verify(self.archive,b))
        b["certificate_sha256"]=a.prior.sha({k:v for k,v in b.items() if k!="certificate_sha256"})
        self.assertFalse(a.verify(self.archive,b))

if __name__=="__main__":unittest.main()
