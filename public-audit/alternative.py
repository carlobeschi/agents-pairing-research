from audit import *
with open('alternative.csv','w') as f:
 w=csv.writer(f);w.writerow('effort protocol task repeat turn rule blocks sha256 logged total reference audited outcomes status'.split())
 for k,j,b,p in jobs():
  text=D[k]['turns'][j-1]['text']
  a=re.findall(r'```python\s*\n(.*?)```',text,re.S)
  if a and a[-1].strip()!=b[-1].strip():
   w.writerow(run((k,j,a,p)))
