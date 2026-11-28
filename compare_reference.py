"""Compare fresh calculations with references; diagnose discrepancies by column."""
from pathlib import Path
import argparse,json
import numpy as np
import pandas as pd
from semantic_access.gibbs import uncertain_bound,optimal_time
ROOT=Path(__file__).resolve().parent

def compare_table(actual,expected,name):
    issues=[];diagnostics={}
    if actual.shape!=expected.shape or list(actual.columns)!=list(expected.columns):
        return [dict(column=None,reason='shape or column mismatch',actual_shape=list(actual.shape),expected_shape=list(expected.shape),actual_columns=list(actual.columns),expected_columns=list(expected.columns))],diagnostics
    for column in expected:
        a,b=actual[column],expected[column]
        if name=='02/sampling_design.csv' and column=='numerical_time':
            differences=[];objective_errors=[]
            for i,row in actual.iterrows():
                t=float(row[column]);h=float(row.horizon)
                if not np.isfinite(t) or not 0<t<=h:
                    issues.append(dict(column=column,row=int(i),reason='candidate outside (0,horizon]'));continue
                optimum=optimal_time(row.m0,eta=row.eta,eta0=row.eta0,horizon=h)
                masses=(row.m0,(1-row.m0)/2,(1-row.m0)/2)
                error=abs(float(uncertain_bound(t,row.eta,row.eta0,masses)-uncertain_bound(optimum,row.eta,row.eta0,masses)))
                objective_errors.append(error);differences.append(abs(t-float(b.iloc[i])))
                if not np.isfinite(error) or error>2e-10:issues.append(dict(column=column,row=int(i),reason='objective differs from analytic optimum',difference=error,tolerance=2e-10))
            diagnostics=dict(numerical_time_max_coordinate_difference=max(differences,default=None),numerical_time_max_objective_difference=max(objective_errors,default=None),objective_tolerance=2e-10)
            continue
        if not pd.api.types.is_float_dtype(b.dtype):
            same=(a.eq(b)|(a.isna()&b.isna())).to_numpy()
        else:
            try:
                av=a.to_numpy(float);bv=b.to_numpy(float)
                same=np.isclose(av,bv,atol=1e-10,rtol=1e-9,equal_nan=True)&~np.isinf(av)&~np.isinf(bv)
            except (TypeError,ValueError):same=np.zeros(len(a),bool)
        if not np.all(same):
            bad=np.flatnonzero(~same);i=int(bad[0]);entry=dict(column=column,row=i,affected_rows=bad.tolist(),reason='reference mismatch',actual=str(a.iloc[i]),expected=str(b.iloc[i]),tolerance={'absolute':1e-10,'relative':1e-9} if pd.api.types.is_float_dtype(b.dtype) else 'exact')
            try:entry['absolute_difference']=float(abs(float(a.iloc[i])-float(b.iloc[i])))
            except (TypeError,ValueError):pass
            issues.append(entry)
    return issues,diagnostics

def compare(run):
    run=Path(run);records=[]
    for path in sorted((ROOT/'reference').glob('*/*.csv')):
        relative=path.relative_to(ROOT/'reference');fresh=run/relative
        try:issues,diagnostics=compare_table(pd.read_csv(fresh),pd.read_csv(path),relative.as_posix())
        except (OSError,ValueError,AssertionError) as exc:issues=[dict(column=None,reason=type(exc).__name__,message=str(exc))];diagnostics={}
        records.append(dict(table=relative.as_posix(),passed=not issues,issues=issues,diagnostics=diagnostics))
    report=dict(tables=len(records),failure_count=sum(not r['passed'] for r in records),records=records)
    if not records:raise ValueError('No reference tables found.')
    (run/'reference_comparison.json').write_text(json.dumps(report,indent=2)+'\n')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run',required=True)
    r=compare(p.parse_args().run);print(json.dumps({k:v for k,v in r.items() if k!='records'}))
    if r['failure_count']:print(json.dumps([x for x in r['records'] if not x['passed']],indent=2))
    raise SystemExit(bool(r['failure_count']))
