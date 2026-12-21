"""Controls for the persistent learner and its matched baselines."""
import unittest
import numpy as np
from native_relational_qc import extended_learning as e

class ExtendedLearning(unittest.TestCase):
    def test_equivariance_and_total(self):
        n=4;m=32
        a=np.zeros((n+1,n+1,3),dtype=np.int64);a[1,4]=(3,11,90)
        p=e.pool(a,m);self.assertEqual(int(p[:,:,0].sum()),24)
        self.assertTrue(np.array_equal(p,p.transpose(1,0,2)[:,:,[0,2,1]]))
        self.assertTrue(np.array_equal(p[:,:,0],p[::-1,:,0]))
        self.assertTrue(np.array_equal(p[:,:,1]+p[::-1,:,1],m*p[:,:,0]))
        self.assertTrue(np.array_equal(p[:,:,2]+p[:,::-1,2],m*p[:,:,0]))
        # Pooling and prediction preserve the same complementary relation.
        q=e.lookup(p,np.array([[1,4],[3,4],[4,1]]),n,m,128)
        self.assertEqual(int(q[0,0]+q[1,0]),e.S)
        self.assertEqual(int(q[0,1]),int(q[1,1]))
        self.assertTrue(np.array_equal(q[0],q[2,::-1]))
    def test_cold_start(self):
        k=np.array([[0,4],[2,1]])
        a=np.zeros((5,5,3),dtype=np.int64)
        self.assertTrue(np.array_equal(e.lookup(a,k,4,32,16),e.quantize((k+0.5)/5)))
    def test_model_shape_and_tamper(self):
        cfg=e.load_protocol();a=e.empty(cfg)
        self.assertEqual(set(a),set(cfg['evidence_sizes_per_axis']))
        e.state_from(e.model_object(a),cfg,0)
        a[4][0,0,1]=1
        with self.assertRaises(ValueError):e.state_from(e.model_object(a),cfg,0)
    def test_smoke_cannot_publish(self):
        with self.assertRaises(ValueError):e.report({'mode':'smoke'})
    def test_no_update_in_scoring(self):
        cfg=e.load_protocol();state=e.empty(cfg)
        # A legal finite signature subset for control only.
        t=np.array([[e.D,e.D//2],[e.D//2,e.D],[0,e.D//2],[e.D//2,0]]*2,dtype=np.int64)
        e.train_batch(state,0,cfg,t)
        original=e.tr.digest(e.model_object(state))
        first=e.score(state,cfg,{3:t},['unseen_phase_mixture'],42,8)
        self.assertEqual(first,e.score(state,cfg,{3:t},['unseen_phase_mixture'],42,8))
        self.assertEqual(original,e.tr.digest(e.model_object(state)))
    def test_train_update_deterministic(self):
        cfg=e.load_protocol();a=e.empty(cfg);b=e.empty(cfg)
        t=np.array([[e.D,e.D//2],[e.D//2,e.D],[0,e.D//2],[e.D//2,0]]*2,dtype=np.int64)
        e.train_batch(a,0,cfg,t);e.train_batch(b,0,cfg,t)
        self.assertEqual(e.model_object(a),e.model_object(b))
        self.assertEqual(int(a[4][:,:,0].sum()),cfg['batch_episodes'])

if __name__=='__main__':unittest.main()
