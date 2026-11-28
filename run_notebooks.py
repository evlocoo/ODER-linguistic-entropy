"""Execute each notebook in a fresh kernel using this interpreter."""
from pathlib import Path
import argparse,json,os,sys,time,platform,tempfile
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[name]='1'
os.environ['MPLBACKEND']='Agg'
import nbformat
from nbclient import NotebookClient
from jupyter_client.kernelspec import KernelSpecManager

ROOT=Path(__file__).resolve().parent

def execute(run_name):
    if Path(run_name).name!=run_name or run_name in ('','.','..'):raise ValueError('Use a new single directory name.')
    paths=sorted((ROOT/'notebooks').glob('*.ipynb'))
    if len(paths)!=5:raise ValueError('Expected five companion notebooks.')
    output=ROOT/'outputs'/run_name;output.mkdir(parents=True,exist_ok=False)
    (output/'notebooks').mkdir()
    os.environ['LINGUISTIC_RUN_NAME']=run_name
    report=dict(python=platform.python_version(),system=platform.system(),fresh_kernel=True,notebooks=[],passed=False)
    # Ephemeral explicit kernelspec prevents accidental use of a global Python kernel.
    with tempfile.TemporaryDirectory(prefix='linguistic-kernel-') as temp:
        kernel=Path(temp)/'kernels'/'linguistic';kernel.mkdir(parents=True)
        (kernel/'kernel.json').write_text(json.dumps(dict(argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'],display_name='Linguistic companion',language='python')))
        manager=KernelSpecManager(kernel_dirs=[str(kernel.parent)])
        for path in paths:
            print('Executing '+path.name,flush=True);n=nbformat.read(path,as_version=4)
            for cell in n.cells:
                if cell.cell_type=='code':cell.outputs=[];cell.execution_count=None
            start=time.perf_counter()
            client=NotebookClient(n,timeout=600,kernel_name='linguistic',resources={'metadata':{'path':str(ROOT)}})
            client.create_kernel_manager();client.km.kernel_spec_manager=manager
            try:client.execute()
            except Exception as exc:
                report['failure']=dict(notebook=path.name,type=type(exc).__name__)
                (output/'execution.json').write_text(json.dumps(report,indent=2)+'\n')
                nbformat.write(n,output/'notebooks'/path.name)
                raise
            for cell in n.cells:cell.metadata.pop('execution',None)
            nbformat.write(n,output/'notebooks'/path.name)
            report['notebooks'].append(dict(name=path.name,code_cells=sum(c.cell_type=='code' for c in n.cells),seconds=time.perf_counter()-start,error_outputs=sum(o.output_type=='error' for c in n.cells if c.cell_type=='code' for o in c.outputs)))
    report['passed']=all(x['error_outputs']==0 for x in report['notebooks'])
    (output/'execution.json').write_text(json.dumps(report,indent=2)+'\n');return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run-name',required=True)
    print(json.dumps(execute(p.parse_args().run_name),indent=2))
