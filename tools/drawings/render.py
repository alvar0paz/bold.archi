import math
from plans import *
S=50          # screen px per metre, same for every plan
PAD=1.3       # metres of margin around a plan
HW=0.8        # wall cut height, metres
MH=0.32       # height of furniture Bold designed
C45=0.70710678; ISO_Y=0.40824829; ISO_Z=0.81649658

def f(v): return f'{v:.1f}'.rstrip('0').rstrip('.')

def conv(p):
    sc=p['scale']; ox,oy=p['origin']; sx,sy=p.get('shift',(0,0))
    return lambda x,y: ((x+sx-ox)/sc, (y+sy-oy)/sc)

def extents(plans):
    xs=[];ys=[]
    for p in plans:
        cv=conv(p)
        for (x,y,w,h,*_) in p['walls']:
            for (a,b) in [(x,y),(x+w,y+h)]:
                mx,my=cv(a,b); xs.append(mx); ys.append(my)
    return min(xs),min(ys),max(xs),max(ys)

class Frame:
    """Maps a plan (metres) into the shared box (screen px at S)."""
    def __init__(self, plans):
        x0,y0,x1,y1=extents(plans)
        self.x0=x0-PAD; self.y0=y0-PAD
        self.W=(x1-x0+2*PAD)*S; self.H=(y1-y0+2*PAD)*S
    def P(self,p):
        cv=conv(p)
        def T(x,y):
            mx,my=cv(x,y); return ((mx-self.x0)*S,(my-self.y0)*S)
        return T
    def L(self,p,v): return v/p['scale']*S

def arcpath(T,L,p,d):
    hx,hy,r,a0,a1=d
    X,Y=T(hx,hy); R=L(p,r)
    pa=(X+R*math.cos(math.radians(a0)),Y+R*math.sin(math.radians(a0)))
    pb=(X+R*math.cos(math.radians(a1)),Y+R*math.sin(math.radians(a1)))
    sweep=1 if ((a1-a0)%360)<180 else 0
    leaf=f'<path d="M{f(X)} {f(Y)} L{f(pa[0])} {f(pa[1])}" style="stroke: {{{{hair}}}}; stroke-width: 1.4"></path>'
    arc=f'<path d="M{f(pa[0])} {f(pa[1])} A{f(R)} {f(R)} 0 0 {sweep} {f(pb[0])} {f(pb[1])}" style="stroke: {{{{hairSoft}}}}; stroke-width: 1; stroke-dasharray: 3 3; fill: none"></path>'
    return leaf+arc

def cone(T,v,cls):
    n,x,y,a=v; X,Y=T(x,y); R=2.3*S; sp=28
    p1=(X+R*math.cos(math.radians(a-sp)),Y+R*math.sin(math.radians(a-sp)))
    p2=(X+R*math.cos(math.radians(a+sp)),Y+R*math.sin(math.radians(a+sp)))
    return (f'<path class="cone {cls}{n}" style="fill: {{{{cone}}}}" d="M{f(X)} {f(Y)} L{f(p1[0])} {f(p1[1])} A{f(R)} {f(R)} 0 0 1 {f(p2[0])} {f(p2[1])} Z"></path>'
            f'<circle class="dot {cls}{n}" style="fill: {{{{ink}}}}" cx="{f(X)}" cy="{f(Y)}" r="3.5"></circle>')

def floor_svg(fr,p,cls,upright=False,label_size=15):
    T=fr.P(p); out=[]
    pts=' '.join(f'{f(a)},{f(b)}' for a,b in (T(x,y) for x,y in p['floor']))
    out.append(f'<polygon points="{pts}" style="fill: {{{{floor}}}}"></polygon>')
    for (x1,y1,x2,y2) in p['glass']:
        a=T(x1,y1); b=T(x2,y2)
        nx,ny=(0,2.2) if abs(b[1]-a[1])<abs(b[0]-a[0]) else (2.2,0)
        for s in (-1,1):
            out.append(f'<path d="M{f(a[0]+s*nx)} {f(a[1]+s*ny)} L{f(b[0]+s*nx)} {f(b[1]+s*ny)}" style="stroke: {{{{hair}}}}; stroke-width: 1"></path>')
    for d in p['doors']: out.append(arcpath(T,fr.L,p,d))
    st='style="stroke: {{hairSoft}}; stroke-width: 1; fill: none"'
    for sh in p['furn']:
        k=sh[0]
        if k==R:
            a=T(sh[1],sh[2]); out.append(f'<rect x="{f(a[0])}" y="{f(a[1])}" width="{f(fr.L(p,sh[3]))}" height="{f(fr.L(p,sh[4]))}" {st}></rect>')
        elif k==C:
            a=T(sh[1],sh[2]); out.append(f'<circle cx="{f(a[0])}" cy="{f(a[1])}" r="{f(fr.L(p,sh[3]))}" {st}></circle>')
        elif k==E:
            a=T(sh[1],sh[2]); out.append(f'<ellipse cx="{f(a[0])}" cy="{f(a[1])}" rx="{f(fr.L(p,sh[3]))}" ry="{f(fr.L(p,sh[4]))}" {st}></ellipse>')
        elif k==L:
            a=T(sh[1],sh[2]); b=T(sh[3],sh[4]); out.append(f'<path d="M{f(a[0])} {f(a[1])} L{f(b[0])} {f(b[1])}" {st}></path>')
    for v in p['views']: out.append(cone(T,v,cls))
    if p.get('entry'):
        x,y,a=p['entry']; X,Y=T(x,y); r=11
        pts=[(X+r*math.cos(math.radians(a)),Y+r*math.sin(math.radians(a))),
             (X+r*math.cos(math.radians(a+140)),Y+r*math.sin(math.radians(a+140))),
             (X+r*math.cos(math.radians(a-140)),Y+r*math.sin(math.radians(a-140)))]
        out.append('<polygon points="'+' '.join(f'{f(a_)},{f(b_)}' for a_,b_ in pts)+'" style="fill: #D7FF3D"></polygon>')
    for lab in p['labels']:
        x,y,t=lab[:3]; es=lab[3] if len(lab)>3 else t
        X,Y=T(x,y)
        if es!=t:
            out.append(f'<text class="l-es" x="{f(X)}" y="{f(Y)}" style="fill: {{{{ink}}}}; font-family: \'JetBrains Mono\', monospace; font-size: {label_size}px; font-weight: 700; letter-spacing: 0.1em">{es}</text>')
            cls_en=' class="l-en"'
        else: cls_en=''
        out.append(f'<text{cls_en} x="{f(X)}" y="{f(Y)}" style="fill: {{{{ink}}}}; font-family: \'JetBrains Mono\', monospace; font-size: {label_size}px; font-weight: 700; letter-spacing: 0.1em">{t}</text>')
    return '\n'.join(out)

def boxes(fr,p,items,top,sd,wd,h_default,delay0,topline=False):
    """Extruded boxes (walls or made furniture). Visible faces in true iso: top, south, west."""
    T=fr.P(p); out=[]
    for i,it in enumerate(items):
        x,y,w,h=it[:4]; hm=it[4] if len(it)>4 else h_default
        X,Y=T(x,y); Wd=fr.L(p,w); Hd=fr.L(p,h); Z=hm*S
        d=f'{delay0+i*0.04:.2f}s'
        tl=' box-shadow: inset 0 0 0 1px {{ink}};' if topline else ''
        out.append(f'<div style="position: absolute; left: {f(X)}px; top: {f(Y)}px; width: {f(Wd)}px; height: {f(Hd)}px; background: {top};{tl} transform: translateZ({f(Z)}px); animation: rise 1.4s cubic-bezier(.7,0,.2,1) {d} both"></div>')
        out.append(f'<div style="position: absolute; left: {f(X)}px; top: {f(Y+Hd)}px; width: {f(Wd)}px; height: {f(Z)}px; background: {sd}; transform-origin: 0 0; transform: rotateX(90deg); animation: upS 1.4s cubic-bezier(.7,0,.2,1) {d} both"></div>')
        out.append(f'<div style="position: absolute; left: {f(X-Z)}px; top: {f(Y)}px; width: {f(Z)}px; height: {f(Hd)}px; background: {wd}; transform-origin: 100% 0; transform: rotateY(90deg); animation: upW 1.4s cubic-bezier(.7,0,.2,1) {d} both"></div>')
    return '\n'.join(out)

def project(fr,X,Y,Z):
    dx=X-fr.W/2; dy=Y-fr.H/2
    return (fr.W/2+C45*(dx+dy), fr.H/2+ISO_Y*(dy-dx)-ISO_Z*Z)

def iso(plans, cls, levels=None, new_keys=(), area_w=600, area_h=560, delay0=0.2, level_labels=None, reg=None, s=None):
    global S
    old=S
    if s: S=s
    try:
        return _iso(plans, cls, levels, new_keys, area_w, area_h, delay0, level_labels, reg)
    finally:
        S=old

def _iso(plans, cls, levels, new_keys, area_w, area_h, delay0, level_labels, reg):
    """Returns HTML for one plan area: a relative box with the iso drawing centred inside."""
    fr=Frame(plans)
    levels=levels or {p['key']:0 for p in plans}
    # bbox of projected drawing
    pts=[]
    for p in plans:
        z=levels[p['key']]
        for (a,b) in [(0,0),(fr.W,0),(0,fr.H),(fr.W,fr.H)]:
            for zz in (z, z+HW*S, z+1.7*S):
                pts.append(project(fr,a,b,zz))
    # tighter bbox using wall corners
    pts=[]
    for p in plans:
        T=fr.P(p); z=levels[p['key']]
        for (x,y,w,h,*_) in p['walls']:
            for (a,b) in [(x,y),(x+w,y),(x,y+h),(x+w,y+h)]:
                X,Y=T(a,b)
                pts.append(project(fr,X,Y,z)); pts.append(project(fr,X,Y,z+HW*S))
        for v in p['views']:
            X,Y=T(v[1],v[2]); pts.append(project(fr,X,Y,z+1.7*S+14))
    minx=min(a for a,b in pts); maxx=max(a for a,b in pts); miny=min(b for a,b in pts); maxy=max(b for a,b in pts)
    ox=(area_w-(maxx-minx))/2-minx; oy=(area_h-(maxy-miny))/2-miny
    out=[f'<div style="position: relative; width: {area_w}px; height: {area_h}px">']
    out.append(f'<div style="position: absolute; left: {f(ox)}px; top: {f(oy)}px; width: {f(fr.W)}px; height: {f(fr.H)}px; transform: rotateX(54.7356deg) rotateZ(-45deg); transform-style: preserve-3d">')
    for p in plans:
        z=levels[p['key']]
        new = p['key'] in new_keys
        out.append(f'<div style="position: absolute; inset: 0; transform-style: preserve-3d; transform: translateZ({f(z)}px)">')
        out.append(f'<svg viewBox="0 0 {f(fr.W)} {f(fr.H)}" style="position: absolute; left: 0; top: 0; width: {f(fr.W)}px; height: {f(fr.H)}px; overflow: visible">')
        out.append(floor_svg(fr,p,cls))
        out.append('</svg>')
        if new: out.append(boxes(fr,p,p['walls'],'#D7FF3D','{{wS}}','{{wW}}',HW,delay0+0.5,topline=True))
        else:   out.append(boxes(fr,p,p['walls'],'{{wTop}}','{{wS}}','{{wW}}',HW,delay0))
        out.append(boxes(fr,p,[m[:4] for m in p['made']],'{{mTop}}','{{mS}}','{{mW}}',MH,delay0+0.6))
        out.append('</div>')
    out.append('</div>')
    # upright viewpoint badges at eye height
    for p in plans:
        T=fr.P(p); z=levels[p['key']]
        for v in p['views']:
            X,Y=T(v[1],v[2])
            fx,fy=project(fr,X,Y,z); ex,ey=project(fr,X,Y,z+1.6*S)
            out.append(f'<div aria-hidden="true" style="position: absolute; left: {f(ox+fx)}px; top: {f(oy+ey)}px; width: 1px; height: {f(fy-ey)}px; background: {{{{ink}}}}; opacity: 0.45"></div>')
            out.append(f'<span class="badge {cls}{v[0]}" style="position: absolute; left: {f(ox+ex-12)}px; top: {f(oy+ey-24)}px; border-color: {{{{ink}}}}; background: {{{{ground}}}}; color: {{{{ink}}}}">{v[0]}</span>')
    for key,text in (level_labels or {}).items():
        p=[q for q in plans if q['key']==key][0]; T=fr.P(p); z=levels[key]
        cs=[project(fr,*T(x,y),z) for x,y in p['floor']]
        lx,ly=min(cs,key=lambda c:c[0])
        out.append(f'<span style="position: absolute; left: {f(ox+lx-8)}px; top: {f(oy+ly+14)}px; transform: translateX(-100%); white-space: nowrap; text-align: right; font-size: 11px; line-height: 1.4; text-transform: uppercase; color: {{{{muted}}}}">{text}</span>')
    if reg:
        key=reg; p=[q for q in plans if q['key']==key][0]; T=fr.P(p); z=levels[key]
        cs=[(project(fr,*T(x,y),0),project(fr,*T(x,y),z)) for x,y in p['floor']]
        pick=[min(cs,key=lambda c:c[0][0]),max(cs,key=lambda c:c[0][0]),max(cs,key=lambda c:c[0][1])]
        for (a,b) in pick:
            out.append(f'<div aria-hidden="true" style="position: absolute; left: {f(ox+a[0])}px; top: {f(oy+b[1])}px; height: {f(a[1]-b[1])}px; border-left: 1px dashed {{{{line}}}}"></div>')
    out.append('</div>')
    return '\n'.join(out)

def footprint(p, s=8, color='{{plaster}}'):
    cv=conv(p); xs=[];ys=[]
    for (x,y,w,h,*_) in p['walls']:
        for (a,b) in [(x,y),(x+w,y+h)]:
            mx,my=cv(a,b); xs.append(mx); ys.append(my)
    x0,y0=min(xs),min(ys); W=(max(xs)-x0)*s; H=(max(ys)-y0)*s
    r=[]
    if p.get('floor'):
        pts=' '.join(f'{f((cv(x,y)[0]-x0)*s)},{f((cv(x,y)[1]-y0)*s)}' for x,y in p['floor'])
        r.append(f'<polygon points="{pts}" style="opacity: 0.35"></polygon>')
    else:
        r.append(f'<rect x="0" y="0" width="{f(W)}" height="{f(H)}" style="opacity: 0.35"></rect>')
    for (x,y,w,h,*_) in p['walls']:
        mx,my=cv(x,y)
        r.append(f'<rect x="{f((mx-x0)*s)}" y="{f((my-y0)*s)}" width="{f(max(w/p["scale"]*s,1.5))}" height="{f(max(h/p["scale"]*s,1.5))}"></rect>')
    return f'<svg viewBox="0 0 {f(W)} {f(H)}" aria-hidden="true" style="width: {f(W)}px; height: {f(H)}px; fill: {color}; display: block; overflow: visible">'+''.join(r)+'</svg>'

def flat(plans, cls, s=None, offsets=None, new_keys=(), label_size=11, show_dims=True):
    """Top view SVG. Same data, same scale rules. offsets: {key:(dx_m,dy_m)} to lay floors side by side."""
    global S
    old=S
    if s: S=s
    offsets=offsets or {}
    # frame over all plans with offsets applied
    items=[]
    for p in plans:
        q=dict(p); dx,dy=offsets.get(p['key'],(0,0))
        sx,sy=q.get('shift',(0,0)); q['shift']=(sx+dx*p['scale'],sy+dy*p['scale']); items.append(q)
    fr=Frame(items); out=[]
    for p in items:
        T=fr.P(p)
        out.append(floor_svg(fr,p,cls,label_size=label_size).replace('letter-spacing: 0.1em','letter-spacing: 0.08em'))
        wf='#D7FF3D; stroke: {{ink}}; stroke-width: 1' if p['key'] in new_keys else '{{wTop}}'
        for (x,y,w,h,*_) in p['walls']:
            X,Y=T(x,y); out.append(f'<rect x="{f(X)}" y="{f(Y)}" width="{f(fr.L(p,w))}" height="{f(fr.L(p,h))}" style="fill: {wf}"></rect>')
        for (x,y,w,h,*_) in p['made']:
            X,Y=T(x,y); out.append(f'<rect x="{f(X)}" y="{f(Y)}" width="{f(fr.L(p,w))}" height="{f(fr.L(p,h))}" style="fill: {{{{mTop}}}}"></rect>')
        for v in p['views']:
            X,Y=T(v[1],v[2])
            out.append(f'<g class="fb {cls}{v[0]}"><circle cx="{f(X)}" cy="{f(Y)}" r="10" style="fill: {{{{ground}}}}; stroke: {{{{ink}}}}; stroke-width: 1"></circle><text x="{f(X)}" y="{f(Y+3.6)}" style="fill: {{{{ink}}}}; font-family: \'JetBrains Mono\', monospace; font-size: 10px; font-weight: 700; text-anchor: middle">{v[0]}</text></g>')
    svg=f'<svg viewBox="0 0 {f(fr.W)} {f(fr.H)}" style="width: {f(fr.W)}px; height: {f(fr.H)}px; overflow: visible; display: block">'+'\n'.join(out)+'</svg>'
    S=old
    return svg, fr.W, fr.H
