def order(a,m,n):
 if not(1<=a<=10**18 and 1<=m<=10**18 and pow(a,n,m)==1%m):return False
 d=2;v=n
 while d*d<=v:
  if v%d==0:
   if pow(a,n//d,m)==1%m:return False
   while v%d==0:v//=d
  d+=1
 return v==1 or pow(a,n//v,m)!=1%m
def xor_opt(s,x):
 it=iter(map(int,s.split()));n,m=next(it),next(it)
 edges=[(next(it)-1,next(it)-1,next(it)) for _ in range(m)]
 adj=[[] for _ in range(n)]
 for i,j,z in edges:adj[i].append((j,z));adj[j].append((i,z))
 seen={};opt=0
 for i in range(n):
  if i in seen:continue
  seen[i]=0;group=[i]
  for j in group:
   for k,z in adj[j]:
    r=z^seen[j]
    if k not in seen:seen[k]=r;group.append(k)
    elif seen[k]!=r:return x==[-1]
  for b in range(30):
   c=sum((seen[k]>>b)&1 for k in group)
   opt+=min(c,len(group)-c)<<b
 return len(x)==n and min(x)>=0 and sum(x)==opt and all(x[i]^x[j]==z for i,j,z in edges)
assert order(4,9,3) and order(2,1,1) and not order(1,9,3) and not order(0,1,1)
assert xor_opt('2 1 1 2 3',[1,2]) and not xor_opt('2 1 1 2 3',[4,7]) and xor_opt('1 1 1 1 1',[-1]) and not xor_opt('1 0',[-1])
special=['arc191_c','abc396_e']
def ok(t,q,o):
 if t not in special:return o.split()==q['output'].split()
 x=list(map(int,o.split()))
 if t=='abc396_e':return xor_opt(q['input'],x)
 ns=list(map(int,q['input'].split()))[1:]
 return len(x)==2*len(ns) and all(order(a,m,n) for a,m,n in zip(x[::2],x[1::2],ns))
def valid(s,out):
 it=iter(map(int,s.split()));o=iter(out.split())
 try:
  for _ in range(next(it)):
   r,b=next(it),next(it)
   if r%2 or (not r and b%2):
    if next(o)!='No':return False
    continue
   if next(o)!='Yes':return False
   seq=[]
   for j in range(r+b):seq.append((next(o),int(next(o)),int(next(o))))
   if len({(x,y) for c,x,y in seq})!=r+b or sum(c=='R' for c,x,y in seq)!=r:return False
   for (c,x,y),(_,u,v) in zip(seq,seq[1:]+seq[:1]):
    if not(1<=x<=10**9 and 1<=y<=10**9):return False
    if sorted([abs(x-u),abs(y-v)])!={'R':[0,1],'B':[1,1]}[c]:return False
  return next(o,None)==None
 except (KeyError,ValueError,StopIteration):return False
assert valid('1 2 0','Yes R 1 1 R 2 1') and not valid('1 2 0','Yes R 1 1 R 2 2') and valid('1 1 1','No')
