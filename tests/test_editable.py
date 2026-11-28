import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np
from semantic_access.gibbs import recover_synthetic_target
import compare_reference

class EditableCalibration(unittest.TestCase):
    costs=[0,0,.7,.7,1.9,1.9,3.2,3.2]
    prior=[.05,.10,.08,.12,.10,.15,.12,.28]
    target=[True,False]*4
    times=[0,.4,1.3,2.8]

    def test_certificate_table_follows_edited_notebook_inputs(self):
        import json, io
        from contextlib import redirect_stdout
        from types import SimpleNamespace
        notebook=Path(__file__).resolve().parents[1]/'notebooks/03_Resolution_and_Recovery.ipynb'
        cells=json.loads(notebook.read_text(encoding='utf-8'))['cells']
        code=next(''.join(c['source']) for c in cells if c['cell_type']=='code'
                  and "table(result, 'own_model_groups', output)" in ''.join(c['source']))
        code=code.replace("['cat', 'rat', 'car', 'cow', 'cup']", "['A', 'B', 'C', 'D', 'E']")
        code=code.replace('[0, 1, 1, 2, 2]', '[0, 1, 1, 2, 3]')
        result=SimpleNamespace(tables={})
        with redirect_stdout(io.StringIO()):
            exec(compile(code,str(notebook.name),'exec'),
                 dict(result=result,output=None,table=lambda *args:None))
        rows=result.tables['own_model_groups']
        self.assertEqual([x['cost'] for x in rows if x['target']=='cat only'],[0,1,2,3])
        self.assertEqual([x['candidates'] for x in rows if x['target']=='cat only'],['A','B, C','D','E'])
        self.assertTrue(all(x['target_error_bound'] is None for x in rows if x['target']=='animal'))
        self.assertTrue(all(x['target_error_bound']>0 for x in rows if x['target']=='cat only'))

    def test_four_mixed_levels(self):
        x=recover_synthetic_target(self.costs,self.prior,self.target,self.times,np.linspace(0,4,81))
        np.testing.assert_allclose(x['allocations'],[.05,.08,.10,.12],atol=1e-11,rtol=0)
        np.testing.assert_allclose(x['reconstructed'],x['direct'],atol=1e-11,rtol=0)
        self.assertEqual(x['mixed'].tolist(),[0,1,2,3])

    def test_pure_contribution_and_changed_clock(self):
        x=recover_synthetic_target([0,1,1],[.2,.3,.5],[1,1,0],[.6],[0,.2,1,5],kappa=2)
        np.testing.assert_allclose(x['allocations'],[.2,.3],atol=1e-12,rtol=0)
        np.testing.assert_allclose(x['reconstructed'],x['direct'],atol=1e-12,rtol=0)

    def test_wrong_sample_count_or_duplicate_times(self):
        for times in ([0,.4],[0,.4,.4,2.8]):
            with self.assertRaises(ValueError):recover_synthetic_target(self.costs,self.prior,self.target,times,[0,1])

    def test_comparison_retains_assertion_message(self):
        with TemporaryDirectory() as temp:
            root=Path(temp);(root/'reference/02').mkdir(parents=True);(root/'run/02').mkdir(parents=True)
            for folder in ['reference','run']:(root/folder/'02/example.csv').write_text('value\n1\n')
            with patch.object(compare_reference,'ROOT',root),patch.object(compare_reference,'compare_table',side_effect=AssertionError('allocation row 0 disagrees')):
                report=compare_reference.compare(root/'run')
            issue=report['records'][0]['issues'][0]
            self.assertEqual(report['failure_count'],1)
            self.assertEqual(issue['message'],'allocation row 0 disagrees')

if __name__=='__main__':unittest.main()
