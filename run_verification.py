"""Compute all finite comparisons without loading reference answers."""
import argparse,json,traceback,time
from pathlib import Path
from semantic_access.experiments import SUITES

def verify(output):
    output=Path(output)
    output.mkdir(parents=True,exist_ok=False)
    results=[];exceptions=[];started=time.perf_counter()
    for key,func in SUITES.items():
        try:
            r=func();results.append(r.verify())
        except Exception as exc:
            exceptions.append(dict(suite=key,type=type(exc).__name__,message=str(exc)))
    report=dict(suites=results,exceptions=exceptions,
        record_count=sum(x['record_count'] for x in results),
        failure_count=sum(x['failure_count'] for x in results)+len(exceptions),
        seconds=time.perf_counter()-started)
    (output/'verification.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True)
    a=p.parse_args();report=verify(a.output)
    print(json.dumps({k:v for k,v in report.items() if k not in ('suites','exceptions')}))
    raise SystemExit(bool(report['failure_count']))
