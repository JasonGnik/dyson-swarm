"""Execute frozen project suites, redirecting only report and scratch destinations into v2."""
from pathlib import Path
import os, sys, types
V2=Path(__file__).resolve().parents[1];D=V2.parents[2];work=V2/'.work';out=work/sys.argv[1]
out.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(work),PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',
                  SWARM_EVAL_WORKERS='1',MPLCONFIGDIR=str(work/'mpl'),NUMBA_CACHE_DIR=str(work/'numba'),STELLAR_EVAL_OUTPUT_DIR=str(out))
def execute(name,path,replacements):
    src=path.read_text()
    for before,after in replacements:
        assert before in src,before
        src=src.replace(before,after)
    mod=types.ModuleType(name);mod.__file__=str(path);sys.modules[name]=mod
    exec(compile(src,str(path),'exec'),mod.__dict__)
    return mod
if sys.argv[1]=='engine':
    folder=D/'evals';sys.path.insert(0,str(folder));os.environ['PYTHONPATH']=str(folder)
    suite=execute('engine_ref',folder/'run_evals.py',[('/tmp/dyson-eval-numba',str(work/'numba')),('/tmp/dyson-eval-mpl',str(work/'mpl'))])
else:
    folder=D/'swarm/evals';sys.path.insert(0,str(folder))
    execute('reproduce',folder/'reproduce.py',[('TemporaryDirectory(dir=HERE','TemporaryDirectory(dir='+repr(str(work)))])
    suite=execute('swarm_ref',folder/'run_evals.py',[('from reproduce import HERE, ROOT','from reproduce import ROOT'),('STATUS=("PASS"',f'HERE=Path({str(out)!r})\nSTATUS=("PASS"')])
sys.exit(suite.main())
