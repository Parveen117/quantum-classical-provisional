"""Focused exact controls for the classical-to-native-readout transfer stage."""
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from native_relational_qc import cross_domain_transfer as tr
from native_relational_qc import cross_domain_gate as gate


class CrossDomainTransferTests(unittest.TestCase):
    def setUp(self):
        self.cfg=json.loads(tr.MANIFEST.read_text())
        self.protocol=json.loads(gate.PROTOCOL.read_text())
        self.selection={"global_config":("global",2,1),"context_config":("n_edge",2,1),
                        "static_expert":"beta4"}
        self.sg=tr.learner(self.selection["global_config"],self.cfg)
        self.sc=tr.learner(self.selection["context_config"],self.cfg)
        for i in range(32):
            e=tr.Episode(str(i),8,i%9,32,4+(i*7)%27,None)
            self.sg.update(e);self.sc.update(e)
        self.prior=(0,tr.D//2,tr.D)
        self.rows=[tr.Episode(str(i),8,i%9,32,(i*13)%33,tr.D//2) for i in range(90)]

    def test_exact_native_probability_threshold_and_reflection(self):
        self.assertEqual(tr.probability_cutoff(("1","0"),"1"),tr.D)
        self.assertEqual(tr.probability_cutoff(("-1","0"),"1"),0)
        self.assertEqual(tr.probability_cutoff(("0","0"),"1"),tr.D//2)
        plus=tr.probability_cutoff(("0","1/2"),"1")
        minus=tr.probability_cutoff(("0","-1/2"),"1")
        self.assertEqual(plus+minus,tr.D-1)
        self.assertTrue(plus>tr.D//2)

    def test_complementary_label_rank_invariance(self):
        for k in range(9):
            e=tr.Episode("a",8,k,32,7,None)
            other=e._replace(k=8-k,successes=25)
            p=tr.forecasts(e.n,e.k);q=tr.forecasts(other.n,other.k)
            self.assertEqual(tuple(tr.S-v for v in p),q)
            self.assertEqual(tr.rank_losses(tuple(tr.brier_sum(v,e) for v in p)),
                             tr.rank_losses(tuple(tr.brier_sum(v,other) for v in q)))
            self.assertEqual(tr.key_for(e,"n_strength"),tr.key_for(other,"n_strength"))

    def test_zero_transfer_exact_and_donor_unchanged(self):
        cold=tr.learner(self.selection["context_config"],self.cfg)
        before=tr.digest(self.sc.state())
        for ep in self.rows:
            self.assertEqual(cold.predict(ep),cold.predict(ep,self.sc,0))
            cold.predict(ep,self.sc,32);cold.update(ep)
        self.assertEqual(before,tr.digest(self.sc.state()))

    def test_source_hash_and_disjoint_blocks(self):
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/"x.csv"
            path.write_text("date,value\n"+"".join(f"{year}-01-{(i%28)+1:02},11\n"
                            for year in (2012,2014) for i in range(64)))
            spec={"id":"weather","filename":path.name,"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
                  "reading":"value","event_threshold":"10","group":"quarter","train_end_year":2013}
            cfg=dict(self.cfg,classical_sources=[spec])
            splits,inventory=tr.source_episodes(Path(t),cfg)
            self.assertEqual(len(splits["train"]),1)
            self.assertEqual(len(splits["development"]),1)
            self.assertEqual(inventory[0]["used_in_disjoint_blocks"],128)
            self.assertEqual(splits["train"][0].successes,32)
            path.write_text(path.read_text()+"2015-01-01,1\n")
            with self.assertRaisesRegex(ValueError,"archive hash mismatch"):
                tr.source_episodes(Path(t),cfg)

    def test_episode_blinding_and_causal_outcome_suffix(self):
        first=tr.evaluate_target(self.rows,self.cfg,self.selection,self.sg,self.sc,self.prior,self.prior,trace=True)
        # Future labels and hidden generating metadata cannot change an
        # already-issued forecast. n,k remain the observable evidence.
        changed=[e._replace(identity="hidden",true_cutoff=tr.D,
                            successes=0 if i>=40 else e.successes) for i,e in enumerate(self.rows)]
        second=tr.evaluate_target(changed,self.cfg,self.selection,self.sg,self.sc,self.prior,self.prior,trace=True)
        for a,b in zip(first["receipts"][:41],second["receipts"][:41],strict=True):
            self.assertEqual(a[1:],b[1:])
        self.assertEqual(first["local_target_updates"],len(self.rows))
        self.assertEqual(first["windows"]["all"]["outcome_bits"],len(self.rows)*32)

    def test_matched_fresh_gate_no_future_labels(self):
        priors={"1":self.prior}
        a=gate.gate_run([("1",self.rows)],self.cfg,self.protocol,self.selection,self.sg,self.sc,priors,trace=True)
        changed=[e._replace(successes=32 if i>=40 else e.successes) for i,e in enumerate(self.rows)]
        b=gate.gate_run([("1",changed)],self.cfg,self.protocol,self.selection,self.sg,self.sc,priors,trace=True)
        self.assertEqual(a["receipts"][:41],b["receipts"][:41])
        self.assertEqual(sum(a["windows"]["all"]["transfer_choices"].values()),len(self.rows))
        self.assertEqual(sum(a["windows"]["all"]["model_choices"].values()),len(self.rows))

    def test_bayes_prior_endpoints(self):
        endpoints=(0,tr.D)
        self.assertEqual(tr.model_bayes(8,0,endpoints),0)
        self.assertEqual(tr.model_bayes(8,8,endpoints),tr.S)
        self.assertEqual(tr.model_bayes(8,4,endpoints),tr.S//2)


if __name__=="__main__":
    unittest.main()
