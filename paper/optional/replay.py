from load import *
from validators import *
import subprocess,sys,concurrent.futures as cf
def replay(k):
 e=D[k];t=k[2]; qs=T[t]['public_tests']+T[t]['hidden_tests'];p=len(T[t]['public_tests'])
 r=subprocess.run([sys.executable,'-I','-S','isolate.py'],input=json.dumps([e['final_code'],[q['input'] for q in qs]]),text=True,capture_output=True,timeout=500,env={})
 if r.returncode:return [k,'ERROR',r.returncode,r.stderr[-250:]]
 res=list(map(json.loads,r.stdout.splitlines()));assert len(res)==len(qs)
 def judge(q,o):
  try:return valid(q['input'],o) if t=='arc195_c' else ok(t,q,o)
  except (ValueError,IndexError):return False
 f=[judge(q,o) for q,(_,o) in zip(qs,res)]
 return [k,all(f[p:]),all(f[:p]),max(x for x,y in res),sum(f[p:])]
if __name__=='__main__':
 keys=[k for k,e in D.items() if k[2] in special+['arc195_c'] or e['fail_kind']=='timeout']
 with cf.ThreadPoolExecutor(5) as pool:
  for f in cf.as_completed([pool.submit(replay,k) for k in keys]):print(json.dumps(f.result()),flush=True)
