import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import csv
import numpy as np
R={(r['metric'],r['comparison']):np.array([float(r[k]) for k in ['estimate','lower','upper']]) for r in csv.DictReader(open('estimates.csv'))}
ink='#152f43';teal='#007c75';blue='#3358a1'
mpl.rcParams.update({'font.size':10,'text.color':ink,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
def save(f,n):
 for ext in ['png','pdf']:f.savefig(n+'.'+ext,dpi=220)
 plt.close(f)
def frame(title,sub):
 f=plt.figure(figsize=(9.4,5.5));f.text(.04,.91,title,size=16,weight='bold');f.text(.04,.85,sub,size=10)
 return f
f=frame('Hidden-test success under a five-call budget','Differences in percentage points after targeted regrading. Bars show 95% paired task bootstrap intervals.')
ax=f.add_axes([.30,.17,.44,.61]);ax.set_xlim(-12,18);ax.set_ylim(-.6,9.6)
ax.axvline(0,color=ink,lw=1);ax.grid(axis='x',color='#dfE6e9');ax.set_axisbelow(True)
items=[(l+' '+a,l.title()+'   '+a.title()) for l in ['low','medium'] for a in ['pair - solo','pair - adversarial','adversarial - solo']]+[('effort '+a,'Medium − low   '+a.title()) for a in ['solo','pair','adversarial']]+[('mean effort','Medium − low   Average')]
for i,(k,name) in enumerate(items):
 y=9-i;v,lo,hi=100*R['strict',k];c=teal if i<6 else blue
 ax.plot([lo,hi],[y,y],lw=2,color=c);ax.scatter(v,y,s=39,color=c,zorder=4)
 ax.text(-.04,y,name.replace(' - ',' − '),ha='right',va='center',transform=ax.get_yaxis_transform(),fontsize=9)
 ax.text(1.035,y,f'{v:+.1f}  [{lo:+.1f}, {hi:+.1f}]',transform=ax.get_yaxis_transform(),va='center',fontsize=9)
for y in [6.5,3.5]:ax.axhline(y,color='#ccd7de',lw=.8)
ax.set_yticks([]);ax.set_xticks([-10,-5,0,5,10,15]);ax.tick_params(length=0)
f.text(.04,.045,'38 hard tasks × 4 repeats per condition. Original timeouts retained. Exploratory comparisons, no multiplicity adjustment.',size=9)
save(f,'01-solve-differences')
f=frame('Pair used fewer output tokens at both effort settings','Mean reported output tokens per attempt. The first code turn precedes any feedback from another role.')
ax=f.add_axes([.22,.18,.73,.57]);ax.set_xlim(0,12200);ax.set_ylim(-.7,6.7)
ax.set_xticks(range(0,12000,2000),[f'{v:,}' for v in range(0,12000,2000)]);ax.tick_params(length=0);ax.set_axisbelow(True);ax.grid(axis='x',color='#dfe6e9')
for i,cell in enumerate(['low solo','low pair','low adversarial','medium solo','medium pair','medium adversarial']):
 y=[6,5,4,2,1,0][i];v=R['output',cell][0];x=R['t1',cell][0]
 ax.barh(y,x,height=.65,color=ink,label='First code turn' if i==0 else None)
 ax.barh(y,v-x,left=x,height=.65,color=teal,label='Turns 2–5' if i==0 else None)
 ax.text(x/2,y,f'{x:,.0f}',color='white',ha='center',va='center',size=9)
 ax.text(v+140,y,f'{v:,.0f}',va='center',weight='bold')
 ax.text(-250,y,cell.split()[1].title(),ha='right',va='center')
ax.set_yticks([])
for y,l in [(5,'LOW'),(1,'MEDIUM')]:ax.text(-.285,y,l,transform=ax.get_yaxis_transform(),va='center',size=9,weight='bold',rotation=90,ha='center')
ax.legend(ncol=2,frameon=False,loc='lower left',bbox_to_anchor=(0,1.01))
f.text(.04,.045,'152 attempts per condition. All protocols had three code turns and two feedback turns. Token counts exclude input.',size=9)
save(f,'02-output-tokens')
