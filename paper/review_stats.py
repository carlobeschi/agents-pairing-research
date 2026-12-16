import numpy as np,csv,math,random,statistics
from derived import *
from itertools import product
a=list(csv.DictReader(open('public_audit.csv')))
assert len(a)==216 and all(r['original']==r['reference'] for r in a)
bad=[r for r in a if r['original']!=r['valid'] and r['turn']!='5']
print('pre-final false rejections, episodes',len(bad),len(set(tuple(r.values())[:4] for r in bad)))
for l,p in product(levels,arms):
 z=[tuple(r.values())[:4] for r in bad if (r['effort'],r['protocol'])==(l,p)]
 print(l,p,len(z),len(set(z)))
b={(r['effort'],r['protocol'],r['task'],int(r['repeat'])):int(r['strict']) for r in csv.DictReader(open('episodes.csv'))}
cells=list(product(levels,arms))
def plan(v):
 print('sd and tasks for superiority, NI, equivalence',round(v**.5,4),*[math.ceil(v*((x+.84162123)/.05)**2) for x in [1.959964,1.644854]],math.ceil(v*((1.644854+1.281552)/.05)**2))
# 15 nonzero task differences and 16 discordant repeat pairs imply one double and 14 singles
plan((4.5-1/71)/70)
for l in levels:
 for p in ['solo','adversarial']:
  print(l,p);plan(statistics.variance([sum(b[l,'pair',t,j]-b[l,p,t,j] for j in range(4))/4 for t in T]))
for omit in [[],['arc191_c','arc195_c'],['arc191_c','arc195_c','abc396_e','arc194_c']]:
 ts=sorted(set(T)-set(omit));n=len(ts);rng=random.Random(0)
 W=np.array([np.bincount([rng.randrange(n) for _ in ts],minlength=n) for _ in range(10000)])
 def cube(fn):return np.array([[sum(fn(k,D[k]) for k in [(l,p,t,j) for j in range(4)]) for t in ts] for l,p in cells])
 print(n,'tasks')
 for m,fn in [('output',lambda k,e:e['usage']['output_tokens']),('combined',lambda k,e:e['usage']['output_tokens']+e['usage']['input_tokens']),('visible chars',lambda k,e:sum(e['lengths']))]:
  x=cube(fn);y=W@x.T
  for i,j in [(1,0),(1,2),(4,3),(4,5)]:
   v=100*(1-y[:,i]/y[:,j]);print(m,cells[j],np.round(np.r_[100*(1-x[i].sum()/x[j].sum()),np.sort(v)[[250,9750,62,9938]]],2))
 x=cube(lambda k,e:b[k]);v=(x[3:]-x[:3]).mean(0)/4
 print('effort',np.round(100*np.r_[v.mean(),np.sort(W@v/n)[[250,9750]]],2))
 if n==38:
  for d in [x[3:]-x[:3],(x[3:]-x[:3])[[1,1]]-(x[3:]-x[:3])[[0,2]]]:
   print('effort or interaction',np.round(25*np.c_[d.mean(1),np.sort(W@d.T/n,axis=0)[[250,9750]].T],2))
ts=sorted(T);n=38;rng=random.Random(0)
W=np.array([np.bincount([rng.randrange(n) for _ in ts],minlength=n) for _ in range(10000)])
x=cube(lambda k,e:b[k])
d=np.vstack([x[[1,1,2,4,4,5]]-x[[0,2,0,3,5,3]],x[3:]-x[:3],(x[3:]-x[:3]).mean(0)])
print('Bonferroni ten comparisons pp',25*np.sort(W@d.T/n,axis=0)[[25,9975]].T)
for m in [0,1,2]:
 x=cube(lambda k,e:e['lengths'][0] if m==0 else sum(e['lengths'][m-1::2]))
 print('char reduction first, code turns, feedback turns respectively',np.round(100*(1-x[[1,1,4,4]].sum(1)/x[[0,2,3,5]].sum(1)),2))
