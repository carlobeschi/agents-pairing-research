from load import *
from validators import *
import re,sys,subprocess,csv,concurrent.futures
def rule(t):
 return {'arc191_c':'order','abc396_e':'xor','arc195_c':'cycle','abc398_f':'palindrome','abc398_d':'bit string','arc192_b':'case insensitive','abc398_g':'winner','arc194_e':'yes/no','arc195_b':'yes/no','arc196_d':'yes/no'}.get(t,'integer tokens')
def check(t,q,out):
 a=out.split();b=q['output'].split()
 try:
  if t=='arc195_c':return valid(q['input'],out)
  if t in special:return ok(t,q,out)
  if t=='abc398_f':
   s=q['input'].strip()
   return len(a)==1 and a[0].startswith(s) and a[0]==a[0][::-1] and len(a[0])==len(b[0])
  if t=='arc192_b':return [v.lower() for v in a]==[v.lower() for v in b]
  return a==b
 except (ValueError,IndexError,StopIteration,OverflowError):return False
def jobs():
 for k,e in sorted(D.items()):
  last=''
  for i in (0,2,4):
   u=e['turns'][i];bs=re.findall(r'```(?:python|py)?\s*\n(.*?)```',u['text'],re.S)
   assert bool(bs)==bool(u.get('public'))
   if bs:last=bs[-1].strip()
   yield k,i+1,bs,u.get('public')
  assert last==e['final_code'].strip(),k
def run(job):
 k,j,bs,pub=job;t=k[2];qs=T[t]['public_tests']
 row=[*k,j,rule(t),len(bs)]
 if not bs:return row+['','','','','','','no test']
 src=bs[-1].strip();row+=[hashlib.sha256(src.encode()).hexdigest(),pub['passed'],pub['total']]
 try:compile(src,"submission","exec")
 except SyntaxError:return row+[0,0,"0"*len(qs),"syntax"]
 assert pub['total']==len(qs)
 try:
  p=subprocess.run([sys.executable,'-I','-S','isolate.py'],input=json.dumps([src,[q['input'] for q in qs]]),text=True,capture_output=True,timeout=35,env={})
  r=[json.loads(x) for x in p.stdout.splitlines()]
  if p.returncode or len(r)!=len(qs):return row+['','','','process '+str(p.returncode)+' '+p.stderr[-100:]]
 except subprocess.TimeoutExpired:return row+['','','','timeout']
 ref=[];new=[];err=[]
 for q,(sec,out,exc) in zip(qs,r):
  ref.append(int(not exc and out.split()==q['output'].split()))
  new.append(int(not exc and check(t,q,out)))
  if exc:err.append(exc)
 return row+[sum(ref),sum(new),''.join(map(str,new)),','.join(err) or 'ok']
if __name__=='__main__':
 jobs0=list(jobs())
 with open('turns.csv','w') as f,concurrent.futures.ThreadPoolExecutor(5) as pool:
  w=csv.writer(f);w.writerow('effort protocol task repeat turn rule blocks sha256 logged total reference audited outcomes status'.split())
  for i,r in enumerate(pool.map(run,jobs0)):
   w.writerow(r)
   if i%50==0:f.flush()
