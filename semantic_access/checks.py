"""Computed verification records. Failures retain their numerical context."""
from dataclasses import dataclass,field
import numpy as np

@dataclass
class Result:
    name:str
    tables:dict=field(default_factory=dict)
    series:dict=field(default_factory=dict)
    checks:list=field(default_factory=list)

    def close(self,name,actual,expected,tolerance=1e-11,domain='Declared example',*,allow_scalar=False):
        a,b=np.asarray(actual,float),np.asarray(expected,float)
        compatible=a.shape==b.shape or (allow_scalar and (a.ndim==0 or b.ndim==0))
        finite=bool(np.all(np.isfinite(a)) and np.all(np.isfinite(b)))
        residual=float(np.max(np.abs(a-b))) if finite and compatible and a.size and b.size else None
        self.checks.append(dict(name=name,domain=domain,tolerance=tolerance,
            actual_shape=list(a.shape),expected_shape=list(b.shape),allow_scalar=allow_scalar,
            reason='shape mismatch' if not compatible else 'nonfinite input' if not finite else 'empty input' if not a.size or not b.size else 'numeric comparison',
            residual=residual,passed=residual is not None and residual<=tolerance,
            actual=a.tolist() if a.size<=20 and np.all(np.isfinite(a)) else {'shape':list(a.shape),'finite':bool(np.all(np.isfinite(a)))},
            expected=b.tolist() if b.size<=20 and np.all(np.isfinite(b)) else {'shape':list(b.shape),'finite':bool(np.all(np.isfinite(b)))}))

    def require(self,name,condition,domain='Declared example'):
        self.checks.append(dict(name=name,domain=domain,tolerance='exact predicate',
                               passed=bool(condition)))

    def verify(self):
        return dict(section=self.name,record_count=len(self.checks),
            failure_count=sum(not x['passed'] for x in self.checks),records=self.checks)
