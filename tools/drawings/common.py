CSS = """
text{font-family:'DejaVu Sans Condensed','DejaVu Sans',sans-serif}
.t{font-size:14px;fill:#222}.ts{font-size:12px;fill:#444}.th{font-size:14px;font-weight:bold;fill:#222}
.box{fill:#F1EFE8;stroke:#888;stroke-width:.6}
.leader{stroke:#888;stroke-width:.7;stroke-dasharray:3 3;fill:none}
.c-teal rect,.c-teal circle{fill:#E1F5EE;stroke:#0F6E56;stroke-width:.7}.c-teal text{fill:#085041}
.c-purple rect,.c-purple circle{fill:#EEEDFE;stroke:#534AB7;stroke-width:.7}.c-purple text{fill:#3C3489}
.c-amber rect,.c-amber circle{fill:#FAEEDA;stroke:#854F0B;stroke-width:.7}.c-amber text{fill:#633806}
.c-gray rect,.c-gray circle{fill:#E3E1D8;stroke:#5F5E5A;stroke-width:.7}.c-gray text{fill:#2C2C2A}
"""
def svg(w,h,body,css=CSS,extra=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<style>{css}</style><rect width="{w}" height="{h}" fill="#fff"/>{extra}{body}</svg>')
def txt(x,y,s,cls='ts',anchor='start'):
    return f'<text class="{cls}" x="{x}" y="{y}" dy=".35em" text-anchor="{anchor}">{s}</text>'
def rect(x,y,w,h,cls=None,rx=0,extra=''):
    c=f' class="{cls}"' if cls else ''
    return f'<rect{c} x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" {extra}/>'
def g(cls,inner): return f'<g class="{cls}">{inner}</g>'
def badge(cls,cx,cy,n,r=9): return g(cls,f'<circle cx="{cx}" cy="{cy}" r="{r}"/>'+txt(cx,cy,n,'ts','middle'))
def line(x1,y1,x2,y2,cls=None,stroke='#666',w=0.8):
    if cls: return f'<line class="{cls}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{w}"/>'
def dashed(x,y,w,h,rx=3): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="none" stroke="#666" stroke-width="0.8" stroke-dasharray="4 3"/>'
