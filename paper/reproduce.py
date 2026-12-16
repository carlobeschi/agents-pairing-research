import os,sys,subprocess,csv,hashlib
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
if not __debug__:raise RuntimeError('Enable assertions')
for line in Path('inputs.sha256').read_text().splitlines():
 h,n=line.split()
 assert hashlib.sha256(Path(n).read_bytes()).hexdigest()==h,n
for script,out in [('primary','primary.txt'),('analyse','stats.txt'),('reconcile','timing.txt'),('review_stats','review.txt'),('robustness',None),('figures',None)]:
 result=subprocess.run([sys.executable,script+'.py'],check=True,capture_output=False if not out else True,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',MPLBACKEND='Agg'))
 if out:Path(out).write_bytes(result.stdout)
a=list(csv.DictReader(open('public_audit.csv')))
assert len(set(tuple(r.values())[:5] for r in a))==len(a)==216
for t,target in [('arc191_c',[24,23,20]),('arc195_c',[6,12,14]),('abc396_e',[0,0,0])]:
 assert [sum(r['task']==t and r['turn']==j and r['valid']==r['total'] and r['original']!=r['total'] for r in a) for j in '135']==target
assert '65 36' in Path('review.txt').read_text()
assert '[110 109 112 124 123 122]' in Path('timing.txt').read_text()
assert '[111 113 116 125 124 122]' in Path('timing.txt').read_text()
print('Verified input hashes, grades, feedback and timing. Rebuilt estimates and both figures.')
