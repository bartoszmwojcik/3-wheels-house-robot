import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','docs','book','rys')+os.sep
def save(name,s): open(OUT+name+'.svg','w').write(s)
# ---- fig5 isometric
P=lambda z:f'matrix(5.629 3.25 -5.629 3.25 207 {95-6.5*z:.2f})'
R=lambda x0:f'matrix(-5.629 3.25 0 -6.5 {207+5.629*x0:.2f} {95+3.25*x0:.2f})'
F=lambda y0:f'matrix(5.629 3.25 0 -6.5 {207-5.629*y0:.2f} {95+3.25*y0:.2f})'
def top(z,items): return f'<g transform="{P(z)}">'+''.join(f'<rect x="{a}" y="{b}" width="{w}" height="{h}" fill="{c}"/>' for a,b,w,h,c in items)+'</g>'
def front(y0,items): return f'<g transform="{F(y0)}">'+''.join(f'<rect x="{a}" y="{b}" width="{w}" height="{h}" fill="{c}"/>' for a,b,w,h,c in items)+'</g>'
def right(x0,items): return f'<g transform="{R(x0)}">'+''.join(f'<rect x="{a}" y="{b}" width="{w}" height="{h}" fill="{c}"/>' for a,b,w,h,c in items)+'</g>'
def wheel(x0,fill,extra=''): return f'<g transform="{R(x0)}"><circle cx="18.5" cy="4.5" r="4.5" fill="{fill}"/>{extra}</g>'
s=[]
s.append(f'<g transform="{P(0)}"><rect x="0" y="1" width="21" height="27" fill="#000" fill-opacity="0.12"/></g>')
s.append('<g stroke="#000" stroke-opacity="0.4" stroke-width="0.07">')
s+= [wheel(-1,'#1c1c1c'),wheel(0,'#2a2a2a')]
s.append(top(6.8,[(0,0,20,26,'#CFE3EE')]))
s.append(front(26,[(0,6.4,20,0.4,'#9DBBCB')])); s.append(right(20,[(0,6.4,26,0.4,'#86A5B6')]))
s.append(top(8.0,[(3.1,2.9,4.3,2.2,'#6E9448'),(12.3,2.9,4.8,2.2,'#D24A3A')]))
s.append(front(5.1,[(3.1,6.8,4.3,1.2,'#4B6A2C'),(12.3,6.8,4.8,1.6,'#A33427')]))
s.append(top(11.3,[(3.15,6.3,13.7,4.3,'#3A5F9E')]))
s.append(front(10.6,[(3.15,6.8,13.7,4.5,'#27467A'),(5,8.5,6,1,'#E8C547')]))
s.append(right(16.85,[(6.3,6.8,4.3,4.5,'#1F3A66')]))
s.append(top(8.0,[(0.6,11.1,3.3,4.6,'#A83A3A')])); s.append(front(15.7,[(0.6,6.8,3.3,1.2,'#7A2A2A')])); s.append(right(3.9,[(11.1,6.8,4.6,1.2,'#6A2424')]))
s.append(top(16,[(9.7,13.5,0.6,0.8,'#666')])); s.append(front(14.3,[(9.7,6.8,0.6,9.2,'#555')])); s.append(right(10.3,[(13.5,6.8,0.8,9.2,'#3a3a3a')]))
s.append(top(19.5,[(8.1,12,3.8,3.8,'#4A4A4A'),(8.9,12.8,2.2,2.2,'#6A6A6A')]))
s.append(front(15.8,[(8.1,16,3.8,3.5,'#2B2B2B'),(8.1,17,3.8,0.5,'#C9372C')])); s.append(right(11.9,[(12,16,3.8,3.5,'#1E1E1E')]))
s.append(top(8.0,[(16.1,11.1,3.3,4.6,'#A83A3A')])); s.append(front(15.7,[(16.1,6.8,3.3,1.2,'#7A2A2A')])); s.append(right(19.4,[(11.1,6.8,4.6,1.2,'#6A2424')]))
s.append(front(25.7,[(10.6,8.8,8.8,0.5,'#8F7444'),(11,6.8,0.5,2,'#C8A24A'),(18.5,6.8,0.5,2,'#C8A24A')]))
s.append(top(9.3,[(10.6,18.7,8.8,7,'#C9A66B')])); s.append(right(19.4,[(18.7,8.8,7,0.5,'#6E5A34')]))
s.append(top(10.2,[(12,20,3.5,4,'#222')])); s.append(front(24,[(12,9.3,3.5,0.9,'#111')])); s.append(right(15.5,[(20,9.3,4,0.9,'#0a0a0a')]))
s.append(front(25.7,[(1.1,8.8,8.6,0.5,'#14573A'),(1.6,6.8,0.5,2,'#C8A24A'),(9.1,6.8,0.5,2,'#C8A24A')])); s.append(right(9.7,[(20.3,8.8,5.4,0.5,'#0F4A30')]))
s.append(top(9.3,[(1.1,20.3,8.6,5.4,'#1F7A4D')])); s.append(top(10.5,[(3.2,21.3,3.6,3.4,'#9A9A9A')]))
s.append(front(24.7,[(3.2,9.3,3.6,1.2,'#6E6E6E')])); s.append(right(6.8,[(21.3,9.3,3.4,1.2,'#585858')]))
s.append(top(8.1,[(-0.5,27.2,21,2.1,'#EBDDA6')]))
s.append(front(29.3,[(-0.5,5.4,21,2.7,'#D6C47C')]+[(x,6.1,1.2,1.2,'#2FB59A') for x in (1,7,12,18)])); s.append(right(20.5,[(27.2,5.4,2.1,2.7,'#B9A862')]))
s+= [wheel(20,'#1c1c1c'),wheel(20.5,'#262626'),wheel(21,'#333','<circle cx="18.5" cy="4.5" r="2.8" fill="#8A8A8A"/><circle cx="18.5" cy="4.5" r="0.9" fill="#444"/>')]
s.append('</g>')
for x,y,t,x2,y2,a in [(40,28,'lidar',162,54,'start'),(40,80,'Pi 5 + hub',104,124,'start'),(262,22,'akumulator 6S',224,80,'start'),(262,236,'koło 90 mm',232,198,'start'),(40,226,'zderzak + ToF',96,186,'start')]:
    x1=76 if t=='lidar' else (70 if t=='Pi 5 + hub' else (270 if t.startswith('aku') else (268 if t.startswith('koło') else 80)))
    y1=y+(2 if t=='lidar' else 10 if t=='Pi 5 + hub' else 8 if t.startswith('aku') else -10 if t.startswith('koło') else -10)
    s.append(txt(x,y,t)+line(x1,y1,x2,y2,cls='leader'))
save('fig05_izometria',svg(380,270,''.join(s)))
