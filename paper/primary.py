"""Aggregate reconstruction only. See README."""
from derived import *
from collections import Counter
import numpy as np
d=[sum(int(a['low','pair',t,j]['frozen'])-int(a['low','adversarial',t,j]['frozen']) for j in range(2)) for t in T]
assert Counter(d)=={0:25,1:8,-1:4,-2:1}
# Easy all tied. Sign totals 9:6 imply one positive and one negative medium task.
# Both protocols solved 30/32 medium attempts and only two discordant repeat pairs remain.
counts=Counter(d+[0]*31+[1,-1])
assert counts=={0:56,1:9,-1:5,-2:1}
p=np.array([1,5,56,9],float)/71
q=np.array([1.])
for _ in range(71):q=np.convolve(q,p)
print('Primary exact empirical bootstrap pp',100*np.array([2,*list(np.searchsorted(q.cumsum(),[.025,.975])-142)])/142)
