"""Resolve incomplete batches case by case. CPU limit for replay only."""
from audit import *
def redo(args):
 r,src=args;t=r['task'];out=[]
 for q in T[t]['public_tests']:
  try:
   p=subprocess.run([sys.executable,'-I','-S','isolate.py'],input=json.dumps([src,[q['input']]]),text=True,capture_output=True,timeout=130,env={})
   if p.returncode:out.append(['limit' if p.returncode in (-24,-9) else 'error',None,None]);continue
   sec,o,err=json.loads(p.stdout)
   out.append([err or 'ok',int(not err and o.split()==q['output'].split()),int(not err and check(t,q,o))])
  except subprocess.TimeoutExpired:out.append(['limit',None,None])
 return [*[r[k] for k in ['effort','protocol','task','repeat','turn']],json.dumps(out)]
if __name__=='__main__':
 sources={hashlib.sha256(bs[-1].strip().encode()).hexdigest():bs[-1].strip() for k,j,bs,p in jobs() if bs}
 done=set()
 from pathlib import Path
 if Path('retry.csv').exists():done={tuple(row[:5]) for row in csv.reader(open('retry.csv'))}
 todo=[(r,sources[r['sha256']]) for r in csv.DictReader(open('turns.csv')) if r['logged'] and not r['audited'] and tuple(r.values())[:5] not in done]
 with open('retry.csv','a') as f,concurrent.futures.ThreadPoolExecutor(4) as pool:
  w=csv.writer(f)
  for row in pool.map(redo,todo):w.writerow(row);f.flush()
