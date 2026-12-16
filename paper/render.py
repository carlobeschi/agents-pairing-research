from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as m
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
import re,fitz
from PIL import Image
for f,s in zip('RSB',['Serif-Regular','Sans-Regular','Sans-Bold']):m.registerFont(TTFont(f,'/usr/share/fonts/truetype/liberation/Liberation'+s+'.ttf'))
c=Canvas('PairBench-Draft-2.pdf',pagesize=(595,842));c.setTitle('Five Calls to Solve a Programming Problem');c.setAuthor('Carlo Beschi')
ink='#152940';teal='#006E70'
def label(x,y,t,f='S',size=9,color=teal):
 c.setFillColor(color);c.setFont(f,size);c.drawString(x,y,t)
plots=[]
for n,page in enumerate(open('PairBench-Draft-2.md').read().split('\n---\n'),1):
 label(55,799,'PAIRBENCH     /     RESEARCH DRAFT                                         15 DECEMBER 2026','B')
 label(55,32,'C. BESCHI     /     FIVE CALLS TO SOLVE A PROGRAMMING PROBLEM',size=8);label(515,32,'%02d'%n,'B')
 c.setStrokeColor(teal);c.line(55,788,540,788)
 for step in [0]:
  y=768;fs=12-step*.2
  for a in page.strip().split('\n\n'):
   if a.startswith('|'):
    rows=[[s.strip() for s in r.strip('|').split('|')] for i,r in enumerate(a.splitlines()) if i!=1]
    w=[max(m.stringWidth(s,'B',9) for s in col) for col in zip(*rows)]
    scale=min(1,415/sum(w));gap=(485-sum(w)*scale)/len(w)
    for i,row in enumerate(rows):
     c.setFillColor(ink if not i else ('#eaf4f4' if i%2 else '#f6f8fa'));c.rect(55,y-19,485,19,fill=1,stroke=0);x=55+gap/2
     for j,s in enumerate(row):label(x,y-13,s,'S' if i else 'B',9*scale,ink if i else '#ffffff');x+=w[j]*scale+gap
     y-=19
    y-=5;continue
   if a.startswith('!'):
    width=475-step*8;h=width*396/676.8;y-=h;plots.append((n,a.split('(')[1][:-1].replace('.png','.pdf'),fitz.Rect((595-width)/2,842-y-h,(595+width)/2,842-y)));y-=4;continue
   f,size,col,sp='R',fs,ink,9
   if a.startswith('#'):f,size,col,sp='B',{1:23,2:17,3:12.5}[a.count('#')],teal if a.startswith('###') else ink,11;a=a.lstrip('# ')
   elif a.startswith(('*','Carlo Beschi  ·','[')):f,size,col='S',9.4,teal if a.startswith('*') else ink;a=a.strip('*')
   a=re.sub(r'\[([^]]+)\]\((https[^)]+)\)',r'<link href="\2" color="#006E70">\1</link>',a)
   p=Paragraph(a,ParagraphStyle('p',fontName=f,fontSize=size,leading=size*1.39,textColor=col));y-=p.wrap(485,900)[1];p.drawOn(c,55,y);y-=sp
  assert y>48,(n,y)
 print(n,fs,round(y));c.showPage()
c.save()
with fitz.open('PairBench-Draft-2.pdf') as doc:
 for n,f,rect in plots:
  with fitz.open(f) as chart:doc[n-1].show_pdf_page(rect,chart,0)
 data=doc.tobytes(garbage=4,deflate=True)
open('PairBench-Draft-2.pdf','wb').write(data)
