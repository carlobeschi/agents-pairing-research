import csv,zipfile,io,random
from pathlib import Path
import numpy as np
def read(f):return list(csv.DictReader(io.StringIO(f.decode())))
def data(n):
 b=Path(''+n).read_bytes()
 return read(b)
def index(rows):
 d={(r['effort'],r['protocol'],r.get('task_id',r.get('task')),int(r['repeat'])):r for r in rows}
 assert len(d)==len(rows)
 return d
a=index(data('regrade_by_attempt.csv'));b=index(read(Path('episodes.csv').read_bytes()));t=index(data('timeout_keys.csv'))
assert a.keys()==b.keys() and len(a)==912
assert set(t)=={k for k in b if b[k]['timeout']=='1'} and len(t)==14
for k,r in a.items():
 assert (r['original_solved'],r['corrected_solved'],int(r['changed']))==(b[k]['frozen'],b[k]['strict'],int(b[k]['strict']!=b[k]['frozen']))
assert all(a[k]['corrected_public_pass']==b[k]['public'] for k in a)
for r in data('regrade_by_condition.csv'):
 rows=[v for k,v in a.items() if k[:2]==(r['effort'],r['protocol'])]
 assert len(rows)==int(r['attempts'])==152
 for m in ['original_solved','corrected_solved']:assert sum(int(v[m]) for v in rows)==int(r[m])
ok={k for k,r in t.items() if r['passes_alone_within_10s']=='True'}
assert ok=={k for k,r in t.items() if r['hidden_total']==r['rerun_alone_correct_cases'] and float(r['rerun_alone_slowest_case_s'])<10} and len(ok)==11
tasks=sorted(set(k[2] for k in a));rng=random.Random(0)
w=np.array([np.bincount([rng.randrange(38) for _ in tasks],minlength=38) for _ in range(10000)])
for s in [set(),ok,ok-{('medium','pair','arc196_d',2)}]:
 x=np.array([[sum(int(b[e,p,i,j]['strict'])+int((e,p,i,j) in s) for j in range(4)) for i in tasks] for e in ['low','medium'] for p in ['solo','pair','adversarial']])
 print(x.sum(1))
 def ci(v,n):return np.round(np.r_[v.sum(),np.sort(w@v)[[250,9750]]]*100/n,2)
 print(ci((x[3:]-x[:3]).sum(0),456))
 for i,j in [(1,0),(1,2),(2,0),(4,3),(4,5),(5,3)]: print(i,j,ci(x[i]-x[j],152))
