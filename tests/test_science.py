"""Boundary and regression tests complement the cross-method verifier."""
import unittest
from fractions import Fraction as F
import numpy as np
from semantic_access.gibbs import evaluate,optimal_time,invert_calibration
from semantic_access.resolution import certificate,vanishing_gaps,cluster_bounds
from semantic_access.continuation import adaptive_error,coverage
from semantic_access.checks import Result

class ScientificBoundaries(unittest.TestCase):
    def test_reject_invalid_priors(self):
        for p in ([0,1],[-.1,1.1],[.2,.2],[np.nan,1]):
            with self.assertRaises(ValueError):evaluate(p,[0,1],[True,False],[1])

    def test_cost_origin_invariance(self):
        a=evaluate([.3,.7],[0,2],[True,False],[0,1,1000])
        b=evaluate([.3,.7],[1e6,1e6+2],[True,False],[0,1,1000])
        for key in ('depth','rate','target'):np.testing.assert_allclose(a[key],b[key],atol=1e-13)

    def test_long_time_limit_without_underflow_failure(self):
        a=evaluate([.3,.7],[0,2],[True,False],[1000])
        self.assertAlmostEqual(a['depth'][0],-np.log(.3));self.assertEqual(a['target'][0],1)

    def test_duplicate_calibration_times(self):
        with self.assertRaises(ValueError):invert_calibration([0,1],[.5,.5],[0,1],[1,1],[.5,.5],[0,0])

    def test_certificate_assumptions(self):
        for args in (([0,1],.6,5,1,.01),([0,0],.1,5,1,.01),([0,1],.1,.5,1,.01),([0,1],.1,5,1,np.nan)):
            with self.assertRaises(ValueError):certificate(*args)

    def test_subnormal_vanishing_prior(self):
        d,r=vanishing_gaps(np.nextafter(0.,1.),[0,700])
        self.assertTrue(np.all(np.isfinite(d)) and np.all(np.isfinite(r)))
        self.assertGreater(d[1],0);self.assertGreater(r[1],0)

    def test_nonfinite_cluster_domain(self):
        with self.assertRaises(ValueError):cluster_bounds(np.nan,1,1,1,1,.1)

    def test_zero_measurement_error_boundary(self):
        self.assertEqual(optimal_time(.2,eta=0,eta0=.1,horizon=8),8)
        self.assertEqual(optimal_time(.2,eta=0,eta0=0,horizon=.1),.1)

    def test_invalid_optimal_time(self):
        for m in (0,1,np.nan):
            with self.assertRaises(ValueError):optimal_time(m)

    def test_search_boundary_experiments(self):
        self.assertEqual(adaptive_error(3,4,0),F(1,2))
        self.assertEqual(adaptive_error(3,4,3),0)
        self.assertEqual(adaptive_error(3,4,1,F(1,2)),F(1,3))
        self.assertEqual(adaptive_error(3,4,1,F(1)),0)
        self.assertEqual(coverage([1,2,3],8),1)

    def test_verifier_rejects_nonfinite_and_wrong_answers(self):
        r=Result('failure injection');r.close('nan',np.nan,np.nan);r.close('wrong',1,2)
        self.assertEqual(r.verify()['failure_count'],2)

    def test_invalid_search_model(self):
        for args in ((0,4,1),(2,4,5),(2,4,1,F(1,4))):
            with self.assertRaises(ValueError):adaptive_error(*args)

if __name__=='__main__':unittest.main()
