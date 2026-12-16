from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as m
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path
import pymupdf as fitz
for f,s,mac in zip('SB',['Sans-Regular','Sans-Bold'],['Arial','Arial Bold']):
 font=Path('/usr/share/fonts/truetype/liberation/Liberation'+s+'.ttf')
 if not font.exists():font=Path('/System/Library/Fonts/Supplemental/'+mac+'.ttf')
 m.registerFont(TTFont(f,str(font)))
ink='#152940';teal='#006E70';blue='#364E98';muted='#495D70'
def text(x,y,t,sz=15,col=ink,b=True,center=False):
 c.setFillColor(col);c.setFont('B' if b else 'S',sz)
 (c.drawCentredString if center else c.drawString)(x,y,t)
def save(name):
 c.save()
 with fitz.open(name+'.pdf') as d:d[0].get_pixmap(matrix=fitz.Matrix(2,2)).save(name+'.png')
c=Canvas('workflow.pdf',pagesize=(900,383))
text(9,354,'Who writes the next version?',26)
text(9,325,'Solid boxes show code turns. Outlined boxes show feedback. Follow each row from left to right.',17,muted,False)
for j,h in enumerate(['1   Draft','2   Feedback','3   Revision','4   Feedback','5   Final code']):
 text(249+j*144,283,h,16,muted,True,True)
for i,(label,sub,agents,actions) in enumerate([('Solo','One author','AAAAA',['Writes','Reflects','Revises','Reflects','Revises']),('Pair','Authors alternate','ABBAA',['Writes','Guides','Revises','Guides','Revises']),('Adversarial','Fixed reviewer','ABABA',['Writes','Challenges','Revises','Challenges','Revises'])]):
 y=207-i*79
 text(9,y+32,label,20);text(9,y+9,sub,16,muted,False)
 for j,(a,v) in enumerate(zip(agents,actions)):
  x=249+j*144;col=teal if a=='A' else blue
  if j:
   c.setStrokeColor(muted);c.setLineWidth(1.6);c.line(x-82,y+30,x-63,y+30);c.line(x-69,y+35,x-63,y+30);c.line(x-69,y+25,x-63,y+30)
  c.setStrokeColor(col);c.setFillColor(col if j%2==0 else '#ffffff');c.setLineWidth(2);c.roundRect(x-58,y,116,61,7,fill=1,stroke=1)
  fg='white' if j%2==0 else col
  text(x,y+35,'Alex' if a=='A' else 'Blair',19,fg,True,True);text(x,y+11,v,16,fg,False,True)
text(9,11,'Same model throughout. Public tests follow each submitted program. Hidden tests score the last one.',16,muted,False)
save('workflow')
c=Canvas('scoring.pdf',pagesize=(900,242))
text(8,214,'Medium effort   /   Pair minus solo, in solved attempts',23)
for i,(s,v,a) in enumerate([('Original scoring',5,'120 vs 115'),('Checker corrected',-1,'123 vs 124'),('Code extraction also corrected',-3,'123 vs 126')]):
 y=164-i*51
 text(9,y,s,17,ink,False);text(778,y,a,17,muted,False)
 c.setFillColor(teal if v>0 else blue);c.rect(475+min(v,0)*47,y-5,abs(v)*47,23,stroke=0,fill=1)
 text(475+v*47+(21 if v>0 else -21),y,str(v) if v<0 else '+'+str(v),18,ink,True,True)
c.setStrokeColor(ink);c.line(475,44,475,191)
text(9,12,'Same 152 attempts per protocol at every step. This comparison is exploratory.',16,muted,False)
save('scoring')
