"""Descriptive task-level checks. Run after analyse.py."""
import csv, statistics as st, itertools
rows=list(csv.DictReader(open('episodes.csv')))
tasks=sorted({r['task'] for r in rows})
arms=['solo','pair','adversarial']
def avg(l,a,t,m):
 group=[float(r[m]) for r in rows if r['task']==t and r['effort']==l and r['protocol']==a]
 assert len(group)==4
 return st.mean(group)
with open('robustness.csv','w') as out:
 w=csv.writer(out)
 w.writerow(['effort','comparator','pair_lower_tasks','ties','median_task_saving_pct','min_saving_drop_one_pct','max_saving_drop_one_pct','first_turn_share_pct','fewer_after_turn1_tasks'])
 for l,a in itertools.product(['low','medium'],['solo','adversarial']):
  p,q,u,v=[[avg(l,b,t,m) for t in tasks] for m in ['output','t1'] for b in ['pair',a]]
  loo=[100*(1-(sum(p)-x)/(sum(q)-y)) for x,y in zip(p,q)]
  w.writerow([l,a,sum(x<y for x,y in zip(p,q)),sum(x==y for x,y in zip(p,q)),st.median(100*(1-x/y) for x,y in zip(p,q)),min(loo),max(loo),100*(sum(v)-sum(u))/(sum(q)-sum(p)),sum(x-i<y-j for x,y,i,j in zip(p,q,u,v))])
