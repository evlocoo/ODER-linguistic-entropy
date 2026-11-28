import unittest,json
import numpy as np
import pandas as pd
from semantic_access.checks import Result
from semantic_access.measurement import depth_error,reconstruct_depth,completion_interval,eligible_certificate
from semantic_access.continuation import disclosed_route_trial
from semantic_access.gibbs import optimal_time
from compare_reference import compare_table

class ReviewChecks(unittest.TestCase):
    def test_equal_arrays(self):
        r=Result('shape');r.close('equal',[1,2],[1,2]);self.assertEqual(r.verify()['failure_count'],0)
    def test_wrong_nonscalar_shape(self):
        r=Result('shape');r.close('wrong',[[1],[1]],[1,1],allow_scalar=True)
        self.assertEqual(r.verify()['failure_count'],1);self.assertEqual(r.checks[0]['reason'],'shape mismatch')
    def test_explicit_scalar_only(self):
        r=Result('shape');r.close('implicit',[1,1],1);r.close('explicit',[1,1],1,allow_scalar=True)
        self.assertEqual([x['passed'] for x in r.checks],[False,True])
    def test_nonfinite_diagnostic_json(self):
        r=Result('nonfinite');r.close('bad',[np.nan],[np.nan]);json.dumps(r.verify(),allow_nan=False)
        self.assertEqual(r.checks[0]['reason'],'nonfinite input');self.assertFalse(r.checks[0]['passed'])
    def test_observation_domains(self):
        for args in [(1,0,0,0,1,0),(1,0,0,0,np.inf,2),(-1,0,0,0,1,2)]:
            with self.assertRaises(ValueError):depth_error(*args)
        with self.assertRaises(ValueError):reconstruct_depth([1],0,1,2)
    def test_completion_feasibility(self):
        self.assertEqual(completion_interval([.8,.8],[.8,.8],.2),(0,1))
        self.assertIsNone(completion_interval([.7,.7],[.8,.8],.2))
        self.assertIsNone(completion_interval([.1,.2],[.3,.4],0))
        with self.assertRaises(ValueError):completion_interval([.8,.7],[0,.2])
    def test_mixed_target_rejected(self):
        with self.assertRaises(ValueError):eligible_certificate([0,1,1],[1,1,0],.1,20,1,2e-6)
        self.assertLess(eligible_certificate([0,1,1,2],[1,0,0,0],.1,20,1,2e-6)['bound'],.000321)
    def test_disclosure_and_decoder_controls(self):
        self.assertTrue(all(disclosed_route_trial(c,t)['correct'] for c in range(3) for t in (0,1)))
        self.assertFalse(all(disclosed_route_trial(c,t,broken_disclosure=True)['correct'] for c in range(3) for t in (0,1)))
        self.assertFalse(any(disclosed_route_trial(c,t,broken_decoder=True)['correct'] for c in range(3) for t in (0,1)))
    def design(self):
        t=optimal_time(.2,eta=.01,eta0=.01,horizon=8)
        return pd.DataFrame([dict(m0=.2,eta=.01,eta0=.01,horizon=8,analytic_time=t,numerical_time=t)])
    def test_optimizer_coordinate_drift(self):
        ref=self.design();fresh=ref.copy();fresh.loc[0,'numerical_time']+=2.7e-8
        issues,diagnostic=compare_table(fresh,ref,'02/sampling_design.csv')
        self.assertFalse(issues);self.assertGreater(diagnostic['numerical_time_max_coordinate_difference'],0)
    def test_bad_optimizer_and_domain(self):
        ref=self.design()
        for value in (0,9,.1):
            fresh=ref.copy();fresh.loc[0,'numerical_time']=value
            self.assertTrue(compare_table(fresh,ref,'02/sampling_design.csv')[0])
    def test_other_columns_and_labels_stay_strict(self):
        ref=self.design();fresh=ref.copy();fresh.loc[0,'analytic_time']+=2.7e-8
        issues,_=compare_table(fresh,ref,'02/sampling_design.csv');self.assertEqual(issues[0]['column'],'analytic_time')
        self.assertTrue(compare_table(pd.DataFrame({'label':['B']}),pd.DataFrame({'label':['A']}),'labels.csv')[0])
        self.assertTrue(compare_table(pd.DataFrame({'label':['A','A']}),pd.DataFrame({'label':['A']}),'labels.csv')[0])

if __name__=='__main__':unittest.main()
