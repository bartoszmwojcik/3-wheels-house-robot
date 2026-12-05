import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','docs','book','rys')+os.sep
def save(name,s): open(OUT+name+'.svg','w').write(s)

# ---- fig1 top view numbered
b=[]
b.append(txt(110,12,'przód ↑','ts','middle'))
b.append(rect(40,50,140,182,'box',6))
b.append(dashed(40,90,60,26)+dashed(120,90,60,26))
b.append(txt(70,103,'10','ts','middle')+txt(150,103,'10','ts','middle'))
b.append(g('c-gray',rect(33,72,7,63,rx=2)+rect(180,72,7,63,rx=2)))
b.append(txt(29,103,'11','ts','end'))
b.append(f'<circle cx="110" cy="216" r="9" fill="none" stroke="#666" stroke-width="0.8" stroke-dasharray="4 3"/>'+txt(110,216,'12','ts','middle'))
b.append(g('c-gray',rect(36,27,148,15,rx=4)+txt(110,35,'9','ts','middle')))
b.append(g('c-teal',''.join(rect(x,44,8,6,rx=1) for x in (44,88,124,168))+txt(110,47,'8','ts','middle')))
b.append(g('c-purple',rect(48,52,60,38,rx=4)+txt(78,71,'2','th','middle')))
b.append(g('c-purple',rect(114,52,62,49,rx=4)+txt(145,76,'3','th','middle')))
b.append(g('c-amber',rect(44,122,23,32,rx=3)+rect(153,122,23,32,rx=3)+txt(55.5,138,'5','ts','middle')+txt(164.5,138,'5','ts','middle')))
b.append(g('c-teal',rect(130,127,18,14,rx=2)+txt(139,134,'13','ts','middle')))
b.append(g('c-teal','<circle cx="110" cy="135" r="13"/>'+txt(110,135,'1','th','middle')))
b.append(g('c-amber',rect(62,158,96,30,rx=4)+txt(110,173,'4','th','middle')))
b.append(g('c-amber',rect(62,196,30,16,rx=3)+txt(77,204,'6','ts','middle')))
b.append(g('c-amber',rect(126,196,34,16,rx=3)+txt(143,204,'7','ts','middle')))
b.append(txt(110,250,'tył ↓','ts','middle'))
leg=[('c-teal','Lidar na słupku'),('c-purple','Raspberry Pi 5'),('c-purple','Hub z ESP32-S3'),('c-amber','Akumulator 6S'),('c-amber','Sterowniki G2 ×2'),('c-amber','Przetwornica 5 V'),('c-amber','Wyłącznik + bezpiecznik'),('c-teal','ToF ×4'),('c-gray','Zderzak + 4 styki'),('c-gray','Silniki, pod płytą'),('c-gray','Koła 90 mm'),('c-gray','Kółko tylne'),('c-teal','IMU BNO085')]
for i,(c,t) in enumerate(leg):
    y=45+i*19.5; b.append(badge(c,218,y,i+1)+txt(233,y,t))
for x,c,t in [(30,'c-teal','czujniki'),(108,'c-purple','komputer'),(196,'c-amber','zasilanie'),(286,'c-gray','napęd')]:
    b.append(g(c,rect(x,301,10,10,rx=2))+txt(x+16,306,t))
save('fig01_gora',svg(380,330,''.join(b)))

# ---- fig2 side
b=[]
b.append(txt(21,20,'← przód')+txt(226,20,'tył →','ts','end'))
b.append(line(14,260,250,260))
b.append(rect(127,140,4,72,'box'))
b.append(g('c-teal',rect(115,116,28,24,rx=4)))
b.append(rect(44,212,182,3,'box'))
b.append(line(50,200,50,212,w=1.5)+line(87,200,87,212,w=1.5))
b.append(g('c-purple',rect(46,195,45,5,rx=1)))
b.append(g('c-gray',rect(56,189,20,6,rx=1)))
b.append(g('c-amber',rect(116,204,32,8,rx=2)+rect(152,181,30,31,rx=3)+rect(190,200,16,12,rx=2)))
b.append(g('c-teal',rect(38,204,6,8,rx=1)))
b.append(g('c-gray',rect(21,203,15,18,rx=4)+'<circle cx="97.5" cy="228.5" r="31.5"/>'))
b.append('<circle cx="97.5" cy="228.5" r="13" fill="none" stroke="#666" stroke-width="0.8" stroke-dasharray="4 3"/>')
b.append(line(210,215,210,248,w=1.5)+g('c-gray','<circle cx="210" cy="253" r="7"/>'))
for a in [(62,181,62,189),(84,181,84,195),(151,128,143,128),(168,169,168,181),(112,197,119,204),(195,187,197,200),(216,187,204,200),(24,273,24,221),(44,273,41,212),(228,244,217,250)]:
    b.append(line(*a,cls='leader'))
for c,x,y,n in [('c-purple',62,172,2),('c-purple',84,172,3),('c-teal',160,128,1),('c-amber',168,160,4),('c-amber',108,188,5),('c-amber',195,178,6),('c-amber',217,178,7),('c-teal',44,282,8),('c-gray',24,282,9),('c-gray',97.5,228.5,10),('c-gray',238,240,12)]:
    b.append(badge(c,x,y,n))
b.append(badge('c-gray',97.5,251,11,8))
save('fig02_bok',svg(380,315,''.join(b)))

# ---- fig3 front
b=[]
b.append(line(80,260,300,260))
b.append(rect(188,140,4,72,'box')+g('c-teal',rect(176,116,28,24,rx=4))+rect(120,212,140,3,'box'))
b.append(dashed(120,215,44,26,4)+dashed(216,215,44,26,4))
b.append(g('c-amber',rect(142,181,96,31,rx=3)))
for x in (134,182,200,250): b.append(line(x,200,x,212,w=1.5))
b.append(g('c-purple',rect(128,195,60,5,rx=1)+rect(194,195,62,5,rx=1)))
b.append(g('c-gray',rect(146,189,20,6,rx=1)+rect(116,203,148,18,rx=4)))
b.append(g('c-teal',''.join(rect(x,206,10,8,rx=1) for x in (120,148,222,250))))
b.append(g('c-gray',rect(113,197,7,63,rx=2)+rect(260,197,7,63,rx=2)))
for a in [(232,128,204,128),(137,181,137,195),(226,181,226,195),(256,171,238,186),(103,187,122,205),(283,212,264,212),(283,240,267,240),(160,273,160,241)]:
    b.append(line(*a,cls='leader'))
for c,x,y,n in [('c-teal',240,128,1),('c-purple',137,172,2),('c-purple',226,172,3),('c-amber',262,165,4),('c-teal',96,180,8),('c-gray',292,212,9),('c-gray',160,282,10),('c-gray',292,240,11)]:
    b.append(badge(c,x,y,n))
save('fig03_przod',svg(380,305,''.join(b)))

# ---- fig4 dims
b=[txt(206,34,'mm od przodu płyty')]
b.append(rect(40,50,140,182,'box',4)+g('c-gray',rect(36,27,148,15,rx=4)+rect(33,72,7,63,rx=2)+rect(180,72,7,63,rx=2)))
b.append(dashed(40,90,60,26)+dashed(120,90,60,26))
b.append(g('c-purple',rect(48,52,60,38,rx=4)+txt(78,71,'Pi 5','ts','middle')+rect(114,52,62,49,rx=4)+txt(145,76,'hub','ts','middle')))
b.append(g('c-teal','<circle cx="110" cy="135" r="13"/>')+g('c-amber',rect(62,158,96,30,rx=4)+txt(110,173,'akumulator','ts','middle'))+g('c-gray','<circle cx="110" cy="216" r="6"/>'))
b.append(line(200,50,200,232)+line(192,50,206,50)+line(192,232,206,232))
rows=[(50,'0 przód płyty'),(103.5,'76 oś kół'),(135,'121 lidar'),(158,'154 akumulator'),(188,'197 koniec akum.'),(216,'237 kółko'),(232,'260 tył płyty')]
for y,t in rows:
    if y not in (50,232): b.append(line(190,y,204,y,cls='leader'))
    b.append(txt(212,y,t))
b.append(line(40,248,180,248)+line(40,243,40,253)+line(180,243,180,253)+txt(110,264,'200 płyta','ts','middle'))
b.append(line(33,278,187,278)+line(33,273,33,283)+line(187,273,187,283)+txt(110,294,'220 z kołami','ts','middle'))
save('fig04_wymiary',svg(380,310,''.join(b)))
