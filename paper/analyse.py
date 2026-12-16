import csv,random,numpy as np
from itertools import product
from collections import Counter
levels=['low','medium'];arms=['solo','pair','adversarial']
cells=list(product(levels,arms))
rows=list(csv.DictReader(open('episodes.csv')))
tasks=sorted({r['task'] for r in rows})
keys={(r['effort'],r['protocol'],r['task'],int(r['repeat'])):r for r in rows}
assert len(keys)==len(rows)==912 and set(keys)==set(product(levels,arms,tasks,range(4)))
def cube(m):
 return np.array([[[float(keys[l,a,t,j][m]) for j in range(4)] for t in tasks] for l,a in cells])
S=cube('strict');O=cube('output');P=cube('public')
assert (sum(cube('t'+str(i)) for i in range(1,6))==O).all()
print('changed',Counter((k[2],r['strict']) for k,r in keys.items() if r['strict']!=r['frozen']))
def weights(n):
 rng=random.Random(0)
 return np.array([np.bincount([rng.randrange(n) for _ in range(n)],minlength=n) for _ in range(10000)])/n
W=weights(38)
def ci(v):
 b=np.sort(v);return (b[250],b[9750])
contrasts=[(f'{l} {arms[i]} - {arms[j]}',np.eye(6)[i+d]-np.eye(6)[j+d]) for d,l in [(0,'low'),(3,'medium')] for i,j in [(1,0),(1,2),(2,0)]]
eff=np.eye(6)[3:]-np.eye(6)[:3]
contrasts+=list(zip(['effort '+a for a in arms],eff))+[('mean effort',eff.mean(0))]
contrasts+=[('interaction '+arms[i]+' vs '+arms[j],eff[i]-eff[j]) for i,j in [(1,0),(1,2),(2,0)]]
metrics={m:cube(m) for m in ['frozen','strict','input','output','seconds','public','t1','t2','t3','t4','t5']}
metrics.update(post_first=O-cube('t1'),public_only=P*(1-S),all_timeouts_pass=S+cube('timeout'))
with open('estimates.csv','w') as f:
 w=csv.writer(f);w.writerow(['metric','comparison','estimate','lower','upper'])
 def emit(m,c,v,b):
  a=[round(float(x),6) for x in (v,*ci(b))];w.writerow([m,c,*a])
  if m in ['strict','output ratio','omit3','all_timeouts_pass','post_first ratio'] and (m not in ['omit3','all_timeouts_pass'] or c=='mean effort'):print(m,c,*a)
 for m,X in list(metrics.items())+[('omit3',S),('omit4',S)]:
  omit={'abc396_e','arc191_c','arc195_c'} if m.startswith('omit') else set()
  if m=='omit4':omit.add('arc194_c')
  x=X[:,[t not in omit for t in tasks]].mean(2)
  M=x.mean(1);B=(weights(x.shape[1]) if omit else W)@x.T
  for c,v,b in zip(cells,M,B.T):emit(m,' '.join(c),v,b)
  for c,h in contrasts:
   emit(m,c,M@h,B@h)
   if m in ['output','post_first','t1'] and (h>0).sum()==1:
    i,j=h.argmax(),h.argmin()
    emit(m+' ratio',c.replace(' - ',' / '),M[i]/M[j],B[:,i]/B[:,j])
 for i,(l,a) in enumerate(cells):
  s=S[i];o=O[i]
  emit('solves per 10k output',' '.join((l,a)),10000*s.sum()/o.sum(),10000*(W@s.mean(1))/(W@o.mean(1)))
  print(l,a,int(metrics['frozen'][i].sum()),int(s.sum()),'timeouts',int(cube('timeout')[i].sum()),'public only',int((P[i]*(1-s)).sum()),int(P[i].sum()),'means',*[round(x[i].mean(),1) for x in (O,cube('input'),cube('seconds'),cube('t1'))])
  if i%3:
   z=S[i-i%3];p=(s==z).mean();q=s.mean()*z.mean()+(1-s.mean())*(1-z.mean())
   print('agreement kappa r',p,(p-q)/(1-q),np.corrcoef(s.mean(1),z.mean(1))[0,1])
