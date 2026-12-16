import csv,json,collections,random,numpy as np
from pathlib import Path
def key(r):return tuple(r[k] for k in ['effort','protocol','task','repeat','turn'])
def read(f):return list(csv.DictReader(open(f+'.csv')))
def save(f,rows):
 with open(f+'.csv','w') as g:
  w=csv.DictWriter(g,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
a=read('turns');b={key(r):r for r in read('alternative')}
retry={tuple(x[:5]):json.loads(x[5]) for x in csv.reader(open('retry.csv'))}
assert len({key(r) for r in a})==len(a)==2736
events=[]
for r in a:
 k=key(r);e='';z=b.get(k);note='';nr=0
 if not r['logged']:e='no fresh test'
 elif not r['audited']:
  v=retry[k];nr=sum(x[1] is None for x in v)
  assert len(v)==int(r['total'])
  ref=sum(x[1] or 0 for x in v);passed=sum(x[2] or 0 for x in v)
  note=' '.join(x[0] for x in v)
  if nr:e='incomplete replay'
  else:r['reference']=str(ref);r['audited']=str(passed)
 if not e:
  if r['reference']!=r['logged']:e='reference mismatch'
  elif r['audited']!=r['logged']:e='checker rejection' if r['audited']==r['total'] else 'other checker change'
  else:e='agreement'
 if z:
  assert z['logged']=='0' and z['status']=='ok'
  e='extraction, alternative passes' if z['audited']==z['total'] else 'extraction, alternative fails'
 events.append(dict(**r,classification=e,retry=note,incomplete_cases=nr,alternative_passed=z['audited'] if z else ''))
save('audit_results',events)
def count(rows):
 print(collections.Counter(r['classification'] for r in rows))
 for name in ['checker rejection','extraction, alternative passes','extraction, alternative fails','reference mismatch','incomplete replay']:
  g=[r for r in rows if r['classification']==name]
  print(name,len(g),len({key(r)[:4] for r in g}),len({r['task'] for r in g}),collections.Counter(r['turn'] for r in g))
print('All');count(events)
print('Pre-final');count([r for r in events if r['turn']!='5'])
print('cases',sum(int(r['total'] or 0) for r in events),sum(r['incomplete_cases'] for r in events))
print('exceptions',collections.Counter(r['status'] for r in events))
for r in events:
 if r['classification'] in ['reference mismatch','incomplete replay','other checker change']:print(key(r),r['logged'],r['reference'],r['audited'],r['retry'])
def tally(g):
 early=[r for r in g if r['turn']!='5']
 def n(name,rows):return sum(r['classification']==name for r in rows)
 good=['checker rejection','extraction, alternative passes']
 return dict(slots=len(g),logged=sum(bool(r['logged']) for r in g),incomplete=n('incomplete replay',g),mismatch=n('reference mismatch',g),checker_early=n(good[0],early),checker_final=n(good[0],g)-n(good[0],early),extraction_early=n(good[1],early),extraction_final=n(good[1],g)-n(good[1],early),other_extraction=n('extraction, alternative fails',g),episodes_early=len({key(r)[:4] for r in early if r['classification'] in good}))
tasks=sorted({r['task'] for r in events});assert len(tasks)==38
summary=[dict(task=t,rule=next(r['rule'] for r in events if r['task']==t),**tally([r for r in events if r['task']==t])) for t in tasks]
save('by_task',summary)
cells=[(l,p) for l in ['low','medium'] for p in ['solo','pair','adversarial']]
save('by_condition',[dict(effort=l,protocol=p,**tally([r for r in events if key(r)[:2]==(l,p)])) for l,p in cells])
print(tally(events))
ep=read('episodes')
for group in ['checker','either','all extraction','complete only']:
 keep=[r['task'] for r in summary if not r['checker_early'] and (group=='checker' or not r['extraction_early']) and (group not in ('all extraction','complete only') or not (r['other_extraction']+r['extraction_final'])) and (group!='complete only' or not r['incomplete'])]
 rng=random.Random(0);n=len(keep);W=np.array([np.bincount([rng.randrange(n) for _ in keep],minlength=n) for _ in range(10000)])
 X=np.array([[sum(int(r['output']) for r in ep if (r['effort'],r['protocol'],r['task'])==(l,p,t)) for t in keep] for l,p in cells])
 print(group,n,'excluded',sorted(set(tasks)-set(keep)))
 for i,j in [(1,0),(1,2),(4,3),(4,5)]:
  print(cells[j],np.round(100*np.r_[1-X[i].sum()/X[j].sum(),np.sort(1-(W@X[i])/(W@X[j]))[[250,9750]]],2))
