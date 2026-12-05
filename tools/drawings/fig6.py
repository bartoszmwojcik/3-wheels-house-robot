import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
OX,OY=18.5,5
def X(u): return round(OX+u,2)
def Y(v): return round(OY+v,2)
css="text{font-family:'DejaVu Sans Condensed','DejaVu Sans',sans-serif;fill:#111}.s{font-size:2.8px}.m{font-size:3.4px}.l{font-size:4.2px;font-weight:bold}"
b=[]
def T(u,v,s,c='s',a='start'): b.append(f'<text class="{c}" x="{X(u)}" y="{Y(v)}" dy=".35em" text-anchor="{a}">{s}</text>')
def R(u,v,w,h,dash=True,sw=0.3,fill='none',rx=0): # u,v = front-right corner; w along u, h along v
    d=' stroke-dasharray="2 1.2"' if dash else ''
    b.append(f'<rect x="{X(u)}" y="{Y(v)}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="#000" stroke-width="{sw}"{d}/>')
def C(u,v,r,dash=False,cross=True,sw=0.3):
    d=' stroke-dasharray="2 1.2"' if dash else ''
    b.append(f'<circle cx="{X(u)}" cy="{Y(v)}" r="{r}" fill="none" stroke="#000" stroke-width="{sw}"{d}/>')
    if cross:
        k=r+2
        b.append(f'<line x1="{X(u)-k}" y1="{Y(v)}" x2="{X(u)+k}" y2="{Y(v)}" stroke="#000" stroke-width="0.15"/><line x1="{X(u)}" y1="{Y(v)-k}" x2="{X(u)}" y2="{Y(v)+k}" stroke="#000" stroke-width="0.15"/>')
def L(u1,v1,u2,v2,sw=0.15,dash='4 1 1 1'):
    b.append(f'<line x1="{X(u1)}" y1="{Y(v1)}" x2="{X(u2)}" y2="{Y(v2)}" stroke="#555" stroke-width="{sw}" stroke-dasharray="{dash}"/>')
# plate
R(0,0,260,200,dash=False,sw=0.6,rx=10)
L(0,100,260,100); T(262,100,'',)
L(76,0,76,200)
# motors
for v0,name in [(3,'silnik P'),(112,'silnik L')]:
    R(57.5,v0,37,85,fill='#eee'); T(71,v0+36,name,'m','end'); T(71,v0+42,'37×~85','s','end'); T(71,v0+46,'(zmierz)','s','end')
# cable holes
C(76,95,4,cross=False); C(76,105,4,cross=False); T(80,100,'2× Ø8','s')
# Pi
R(3,103.5,56,85); 
for u in (6.5,55.5):
    for v in (107,165): C(u,v,1.35)
T(31,146,'Raspberry Pi 5','m','middle'); T(31,151,'4× Ø2,7 (M2,5)','s','middle'); T(31,155,'58 × 49 mm','s','middle'); T(31,159,'porty USB/Eth →L','s','middle')
# hub
R(3,6,70,88)
for u in (7,52):
    for v in (10,90): C(u,v,1.6)
T(38,50,'hub: płytka 70×90','m','middle'); T(38,55,'4× Ø3,2 (M3)','s','middle'); T(38,59,'dopasuj do płytki','s','middle')
# G2
R(103,6,46,33); T(126,22.5,'G2 P','m','middle'); R(103,161,46,33); T(126,177.5,'G2 L','m','middle')
# battery
R(154,31,43,138,sw=0.4); T(175.5,100,'akumulator 6S','m','middle'); T(175.5,106,'137×44 mm','s','middle')
for u in (149.5,198.5):
    for v in (49,129): R(u,v,3,22,dash=False,sw=0.3)
T(175.5,76,'paski rzep: 4 szczeliny 22×3','s','middle')
# buck, switch
R(209,126,22,43); T(220,147,'5 V','s','middle')
R(209,29,22,48); T(220,53,'wył.','s','middle'); T(220,58,'+bezp.','s','middle')
# mast, caster
C(121,100,10,dash=True); T(121,115,'słupek lidara','s','middle')
C(237,100,12.5,dash=True); T(237,117,'kółko podporowe','s','middle'); T(237,121,'otwory z kółka','s','middle')
# legend
T(100,46,'─── ciąć / wiercić (stałe)','s'); T(100,50,'- - - obrys elementu: przyłóż go','s'); T(100,54,'i przenieś otwory ołówkiem','s')
T(100,60,'oś kół: u = 76 mm','s'); T(100,64,'u = od przodu płyty','s'); T(100,68,'v = od prawej burty','s')
# front arrow & title
T(18,99.5,'← PRZÓD','l','middle')
T(158,175,'Szablon płyty 1:1 (pleksi 4 mm)','l')
T(158,180.5,'DRUKUJ W 100%, bez dopasowania do strony','m')
# scale bar
b.append(f'<line x1="{X(158)}" y1="{Y(195)}" x2="{X(258)}" y2="{Y(195)}" stroke="#000" stroke-width="0.4"/>')
for k in range(0,101,10):
    h=2 if k%50==0 else 1.2
    b.append(f'<line x1="{X(158+k)}" y1="{Y(195)-h}" x2="{X(158+k)}" y2="{Y(195)+h}" stroke="#000" stroke-width="0.3"/>')
T(208,189,'pasek skali = 100 mm (sprawdź linijką)','s','middle')
body=''.join(b)
s=f'<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210"><style>{css}</style><rect width="297" height="210" fill="#fff"/>{body}</svg>'
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','docs','book','rys','fig06_szablon_plyty.svg'),'w').write(s)
