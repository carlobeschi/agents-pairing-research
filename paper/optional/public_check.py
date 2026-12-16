from replay import *
import re,csv
with open('public_audit.csv','w') as f:
 w=csv.writer(f);w.writerow(['effort','protocol','task','repeat','turn','original','reference','valid','total'])
 for k,e in sorted(D.items()):
  t=k[2]
  if t not in special+['arc195_c']:continue
  qs=T[t]['public_tests']
  for i in [0,2,4]:
   u=e['turns'][i]; src,=re.findall(r'```python\s*\n(.*?)```',u['text'],re.S)
   if i==4:assert src.strip()==e['final_code'].strip()
   p=subprocess.run([sys.executable,'-I','-S','isolate.py'],input=json.dumps([src,[q['input'] for q in qs]]),text=True,capture_output=True,timeout=15,env={},check=True)
   outs=[json.loads(a)[1] for a in p.stdout.splitlines()]
   assert len(outs)==len(qs)
   def judge(q,o):
    try:return valid(q['input'],o) if t=='arc195_c' else ok(t,q,o)
    except (ValueError,IndexError):return False
   w.writerow([*k,i+1,u['public']['passed'],sum(q['output'].split()==o.split() for q,o in zip(qs,outs)),sum(judge(q,o) for q,o in zip(qs,outs)),len(qs)])
