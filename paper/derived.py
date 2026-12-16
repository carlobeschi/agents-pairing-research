import csv
arms=['solo','pair','adversarial']; levels=['low','medium']
def read(name):
 with open(name) as f:rows=list(csv.DictReader(f))
 d={(r['effort'],r['protocol'],r['task'],int(r['repeat'])):r for r in rows}
 assert len(d)==len(rows)==912
 return d
a=read('episodes.csv');c=read('characters.csv')
assert a.keys()==c.keys()
T=sorted(set(k[2] for k in a))
D={k:{'usage':{'input_tokens':int(r['input']),'output_tokens':int(r['output'])},'lengths':[int(c[k]['c'+str(i)]) for i in range(1,6)]} for k,r in a.items()}
