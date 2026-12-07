from shapely.geometry import box
from shapely.ops import unary_union
LETTERS=[(0,[[0,0,1,7],[1,0,3,1],[1,3,3,1],[1,6,1,1],[2.8,6,1.2,1],[4,1,1,2],[4,4,1,2]]),
         (6,[[0,0,5,1],[0,6,5,1],[0,1,1,2],[0,4.2,1,1.8],[4,1,1,5]]),
         (12,[[0,0,1,7],[1,6,4,1]]),
         (18,[[0,0,1,7],[1,0,3,1],[1,6,3,1],[4,1,1,5]])]
def f(v): return f'{v:.1f}'.rstrip('0').rstrip('.')
def ring_paths(geom):
    gs = list(geom.geoms) if hasattr(geom,'geoms') else [geom]
    d=''
    for g in gs:
        for ring in [g.exterior]+list(g.interiors):
            cs=list(ring.coords)
            d+='M'+' L'.join(f'{f(x)} {f(y)}' for x,y in cs[:-1])+' Z '
    return d.strip()

def scene(U=26, N=11, step=13, margin=34, phrase_en="LET’S BUILD SOMETHING BOLD ✦ ", phrase_es="CONSTRUYAMOS ALGO BOLD ✦ ", dur=60, cls='wl', font=20):
    """cls and font let a smaller copy (for phones) keep its lettering readable."""
    rects=[box((ox+x)*U,y*U,(ox+x+w)*U,(y+h)*U) for ox,ws in LETTERS for x,y,w,h in ws]
    u=unary_union(rects)
    R=N*step
    pad=R+margin+20
    W=23*U+2*pad; H=7*U+2*pad
    out=[f'<svg viewBox="{-pad} {-pad} {f(W)} {f(H)}" aria-hidden="true" style="position: absolute; left: 0; top: 0; width: {f(W)}px; height: {f(H)}px; overflow: visible">']
    for k in range(N,0,-1):
        g=u.buffer(k*step, join_style='mitre', mitre_limit=10)
        out.append(f'<path class="ring" d="{ring_paths(g)}" style="fill: none; stroke: #1A1412; stroke-width: 1; animation-delay: {k*0.16:.2f}s"></path>')
    out.append(f'<path d="{ring_paths(u)}" style="fill: #1A1412"></path>')
    out.append('</svg>')
    # text loop around the outer ring
    x0=-(R+margin); y0=-(R+margin); x1=23*U+R+margin; y1=7*U+R+margin
    P=2*((x1-x0)+(y1-y0))
    path=f"M{f(x0)} {f(y0)} H{f(x1)} V{f(y1)} H{f(x0)} Z"
    spans=[]
    for lang,ph in (('en',phrase_en),('es',phrase_es)):
        reps=max(1,round(P/(0.8*font)/len(ph)))
        txt=ph*reps; n=len(txt)
        for i,ch in enumerate(txt):
            if ch==' ': continue
            spans.append(f'<span class="{cls} l-{lang}" style="animation-delay: {-(i/n)*dur:.2f}s">{ch}</span>')
    css=f".{cls}{{position:absolute;left:{pad}px;top:{pad}px;offset-path:path('{path}');offset-rotate:auto;offset-anchor:50% 100%;font-family:'Archivo Variable','Archivo',sans-serif;font-weight:900;font-stretch:112%;font-size:{font}px;line-height:1;color:#1A1412;animation:wrap {dur}s linear infinite}}\n@keyframes wrap{{from{{offset-distance:0%}}to{{offset-distance:100%}}}}\n.ring{{opacity:.28;animation:ripple 4.8s ease-in-out infinite}}\n@keyframes ripple{{0%,30%,100%{{opacity:.28}}12%{{opacity:1;stroke:#B51F38;stroke-width:2px}}}}\n"
    html=f'<div style="position: relative; width: {f(W)}px; height: {f(H)}px">'+'\n'.join(out)+'\n'+''.join(spans)+'</div>'
    return html, css, W, H
if __name__=='__main__':
    h,c,W,H=scene(); print(W,H,len(h))
