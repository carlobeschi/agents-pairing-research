"""Run from any directory with the public repository root as argument."""
import csv,random,statistics,sys,collections
from pathlib import Path
root=Path(sys.argv[1])
def rows(p):return list(csv.DictReader(p.open()))
def key(r):return (r.get('effort','low'),r['protocol'],r['task'],int(r['repeat']))
cases=rows(Path(__file__).with_name('recovered.csv'))
alts={key(r):r['sha256'] for r in rows(root/'public-audit/alternative.csv') if r['turn']=='5'}
assert len(cases)==125 and len(alts)==5
assert {(key(r),int(r['case_index'])) for r in cases}=={(k,i) for k in alts for i in range(25)}
assert all(r['passed']=='1' and alts[key(r)]==r['sha256'] and float(r['duration_s'])<10 for r in cases)
X={key(r):int(r['strict']) for r in rows(root/'paper/episodes.csv')}
Y={key(r):int(r['audited']) for r in rows(root/'analysis/episodes.csv')}
assert all(X[k]==0 for k in alts)
assert all(X[k]==Y[k] for k in X.keys()&Y.keys())
def estimate(d):
 rng=random.Random(0);n=len(d)
 b=sorted(sum(d[rng.randrange(n)] for _ in range(n))*100/n for _ in range(10000))
 print('%.2f [%.2f, %.2f]'%(statistics.mean(d)*100,b[250],b[9750]))
for name,A in [('checker',set()),('extraction',set(alts))]:
 print(name)
 def score(table,l,p,t,n):return sum(table[l,p,t,i] or int((l,p,t,i) in A) for i in range(n))
 ts=sorted(set(k[2] for k in Y))
 a,b=[[score(Y,'low',p,t,2) for t in ts] for p in ['pair','adversarial']]
 print('primary',sum(a),sum(b));estimate([(x-y)/2 for x,y in zip(a,b)])
 ts=sorted(set(k[2] for k in X));g=[]
 for l in ['low','medium']:
  x=[[score(X,l,p,t,4) for t in ts] for p in ['solo','pair','adversarial']]
  g.append([sum(z) for z in zip(*x)])
  print(l,list(map(sum,x)))
  for i,j in [(1,0),(1,2),(2,0)]:estimate([(a-b)/4 for a,b in zip(x[i],x[j])])
 print('effort');estimate([(a-b)/12 for a,b in zip(g[1],g[0])])
