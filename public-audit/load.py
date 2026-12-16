import zipfile,json,gzip,collections,ast,hashlib
Z=zipfile.ZipFile('pairbench-phase3.zip')
T={t['id']:t for t in map(json.loads,gzip.decompress(Z.read(next(n for n in Z.namelist() if n.endswith('.gz')))).splitlines()) if t['split']=='test' and t['difficulty']=='hard'}
D={}
for n in Z.namelist():
 if n.endswith('jsonl'):
  for e in map(json.loads,Z.read(n).splitlines()):
   k=e['effort'],e['protocol'],e['task_id'],e['repeat']
   assert k not in D and e['model']=='codex:gpt-5.6-luna' and e['usage']['calls']==len(e['turns'])==5
   assert e['solved']==(e['hidden_passed']==e['hidden_total']) and e['hidden_total']==len(T[k[2]]['hidden_tests'])
   for m in ['input_tokens','output_tokens','latency_s']:assert abs(sum(u['usage'][m] for u in e['turns'])-e['usage'][m])<1e-5
   D[k]=e
arms=['solo','pair','adversarial'];levels=['low','medium']
assert len(T)==38 and set(D)=={(l,a,t,j) for l in levels for a in arms for t in T for j in range(4)}
