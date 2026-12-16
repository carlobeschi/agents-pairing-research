import sys
from pathlib import Path
import csv,hashlib,subprocess,json
sys.path.insert(0,str(Path.cwd()))
from pairbench import llm,protocols
def sha(s):return hashlib.sha256(s.strip().encode()).hexdigest()
root=Path.home()/'.local/share/openresearch/local-runs'
sources=[]
for prefix,rev in [('33ce3416','3845c73'),('b2bcbf0d','3845c73'),('c41635f5','3c08c59'),('a75bf9b7','3c08c59'),('diag','3c08c59')]:
 d=Path(sys.argv[1]) if prefix=='diag' else next(root.glob(prefix+'*/repo'))
 for name in ['protocols','llm','run','sandbox']:
  file='pairbench/'+name+'.py'
  assert (d/file).read_bytes()==subprocess.check_output(['git','show',rev+':'+file]),(prefix,name)
 if prefix not in ('33ce3416','b2bcbf0d'):sources.extend((d/'runs').glob('*/records.jsonl'))
print('verified five snapshots',len(sources))
actual={};alts={};import re
for path in sources:
 for e in map(json.loads,path.open()):
  last=None
  for i,u in enumerate(e['turns'],1):
   assert (u['agent'],u['role'])==protocols.PROTOCOLS[e['protocol']]['schedule'][i-1]
   if i%2==0:continue
   code=llm.extract_code(u['text']);k=(e['effort'],e['protocol'],e['task_id'],str(e['repeat']),str(i))
   assert k not in actual
   if code:last=code
   actual[k]=sha(code) if code else ''
   b=re.findall(r'```python\s*\n(.*?)```',u['text'],re.S)
   if b and b[-1].strip()!=code.strip():alts[k]=sha(b[-1])
  assert last==e['final_code']
for name,d in [('turns',actual),('alternative',alts)]:
 r={tuple(row.values())[:5]:row['sha256'] for row in csv.DictReader(open('public-audit/'+name+'.csv'))}
 print(name,len(r),len(d),len(set(d.items())^set(r.items())))
 assert d==r
