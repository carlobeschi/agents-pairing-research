"""Check derived results in a temporary copy. No generated submissions are run."""
import csv,hashlib,os,shutil,subprocess,sys,tempfile
from pathlib import Path

base=Path(__file__).resolve().parent
if not __debug__ or os.environ.get('PYTHONOPTIMIZE'):
    raise RuntimeError('Enable Python assertions for the checks.')
with tempfile.TemporaryDirectory() as tmp:
    work=Path(tmp)
    for folder in ('analysis','paper','pairbench','report','public-audit'):
        shutil.copytree(base/folder,work/folder,ignore=shutil.ignore_patterns('__pycache__','data','runs'))
    env=dict(os.environ,XDG_CACHE_HOME=str(work/'cache'),MPLCONFIGDIR=str(work/'mpl'),MPLBACKEND='Agg',OPENBLAS_NUM_THREADS='1')
    def run(*args,folder='.'):
        text=subprocess.check_output([sys.executable,*args],cwd=work/folder,env=env,text=True)
        return text
    def check(ok,msg):
        if not ok:raise ValueError(msg)
    def same(name):
        check((work/name).read_text()==(base/name).read_text(),'Changed result: '+name)
    for filename in ['paper/inputs.sha256','public-audit/inputs.sha256','paper/provenance/SHA256SUMS','report/inputs.sha256']:
        d=work if 'provenance' in filename else (work/filename).parent
        for line in (work/filename).read_text().splitlines():
            h,n=line.split()
            check(hashlib.sha256((d/n).read_bytes()).hexdigest()==h,'Checksum mismatch: '+n)
    run('paper/provenance/export.py')
    same('paper/provenance/prompts.json')
    primary=run('-m','analysis.reproduce')
    same_reference=(base/'report/primary.txt').read_text()
    check(primary==same_reference,'Primary estimates differ')
    print(primary.split('Changed hidden')[0])
    print(run('paper/reproduce.py').strip())
    for f in ['estimates.csv','robustness.csv','timing.txt','review.txt','primary.txt']:
        same('paper/'+f)
    audit=run('summarize.py',folder='public-audit')
    for f in ['audit_results.csv','by_condition.csv','by_task.csv']:
        same('public-audit/'+f)
    for line in (base/'public-audit/summary.txt').read_text().splitlines():
        if line.startswith("('") or line.startswith('complete only '):
            check(line in audit,'Audit mismatch: '+line)
    print('Verified public feedback counts and task exclusion estimates.')
    print(run('report/replay.py').strip())
    result=run('report/sensitivity.py','.')
    check(result==(base/'report/sensitivity.txt').read_text(),'Extraction estimates differ')
    print(result)
    print('PASS: derived analyses match. No model calls or hidden-case execution.')
