"""Static, accessible figure primitives. All coordinates are in a 480 by 280 viewport."""
from dataclasses import dataclass
from html import escape
from hashlib import sha256
from math import cos, pi, sin


@dataclass(frozen=True)
class Frame:
    label: str
    caption: str
    art: str


@dataclass(frozen=True)
class Plate:
    title: str
    reference: str
    frames: tuple


plates = {}
experiments = {}


def plate(slug, title, reference, *frames):
    if slug in plates or not frames or len({f.label for f in frames}) != len(frames):
        raise ValueError(f"Invalid figure for {slug}")
    plates[slug] = Plate(title, reference, frames)


def number(x):
    return f'{x:.2f}'.rstrip('0').rstrip('.')


def points(vertices):
    return ' '.join(f'{number(x)},{number(y)}' for x, y in vertices)


def line(a, b, kind="edge"):
    return f'<line class="{kind}" x1="{number(a[0])}" y1="{number(a[1])}" x2="{number(b[0])}" y2="{number(b[1])}"/>'


def dot(p, kind="point", radius=5):
    return f'<circle class="{kind}" cx="{number(p[0])}" cy="{number(p[1])}" r="{number(radius)}"/>'


def box(x, y, w, h, kind="wash"):
    return f'<rect class="{kind}" x="{number(x)}" y="{number(y)}" width="{number(w)}" height="{number(h)}"/>'


def text(x, y, value, kind="label", anchor="middle"):
    return f'<text class="{kind}" x="{number(x)}" y="{number(y)}" text-anchor="{anchor}">{escape(str(value))}</text>'


def path(vertices, kind="ink", closed=False):
    tag = 'polygon' if closed else 'polyline'
    return f'<{tag} class="{kind}" points="{points(vertices)}"/>'


def ring(n, cx=240, cy=140, radius=103, phase=-pi/2):
    return [(cx+radius*cos(phase+2*pi*i/n), cy+radius*sin(phase+2*pi*i/n)) for i in range(n)]


def graph(vertices, edges, highlight=(), labels=None, radius=4):
    """Draw highlighted edges last so they can be traced through crossings."""
    hi = {frozenset(pair) for pair in highlight}
    segs = [(a, b, frozenset((a,b)) in hi) for a,b in edges]
    art = ''.join(line(vertices[a], vertices[b], 'accent' if active else 'edge')
                  for a,b,active in sorted(segs, key=lambda x:x[2]))
    active_vertices = {v for pair in hi for v in pair}
    for i,p in enumerate(vertices):
        art += dot(p, 'hot' if i in active_vertices else 'point', radius)
        if labels is not None:
            art += text(*p, labels[i], 'node-text')
    return art


def matrix(rows, marked=(), *, cell=32, values=True):
    h, w = len(rows), len(rows[0])
    left, top = (480-w*cell)/2, (280-h*cell)/2
    marks=set(marked)
    art=''
    for r,row in enumerate(rows):
        for c,v in enumerate(row):
            x,y=left+c*cell,top+r*cell
            active=(r,c) in marks
            art+=box(x+1,y+1,cell-2,cell-2,'solid' if active else 'tile')
            if values: art+=text(x+cell/2,y+cell/2,v,'node-text' if active else 'cell-text')
    return art


def bars(pairs, focus=None, *, baseline=None, unit="", maxima=None):
    """Values share a labelled linear axis. Zero and both signed extremes are retained."""
    vals=[v for _,v in pairs]
    lo=min(0,min(vals)); hi=max(0,max(vals),maxima or 0)
    if lo==hi:hi=lo+1
    x0,x1,top,bottom=64,451,35,228
    y=lambda v:bottom-(bottom-top)*(v-lo)/(hi-lo)
    art=''
    for v in sorted(set([lo,0,hi]+([] if baseline is None else [baseline]))):
        art+=line((x0,y(v)),(x1,y(v)),'guide')+text(x0-9,y(v)+4,f'{v:g}' if float(v).is_integer() and abs(v)<100000 else f'{v:.2g}','tick','end')
    if unit: art+=text(x0,19,unit,'tick','start')
    step=(x1-x0)/len(vals)
    for i,(key,v) in enumerate(pairs):
        xc=x0+(i+.5)*step
        style='solid' if focus is None or key==focus else 'soft'
        key_label=escape(str(key),quote=True)
        amount=f'{v:.8g}'
        art+=f'<g class="plot-bin" data-x="{key_label}" data-y="{amount}"><title>{key_label} · {amount}</title>'
        art+=box(xc-step/2,top,step,bottom-top,'bar-hit')
        art+=box(xc-step*.31,min(y(0),y(v)),step*.62,max(1,abs(y(v)-y(0))),style)
        art+='</g>'
        if len(vals)<=13 or i in (0,len(vals)-1) or key==focus or i%5==0:
            art+=text(xc,254,key,'tick')
    return art


def plot(fn, xrange, yrange, pick, *, xlabel, ylabel, fmt=lambda x:f'{x:.2g}'):
    a,b=xrange; c,d=yrange
    xy=lambda x,y:(70+363*(x-a)/(b-a),220-177*(y-c)/(d-c))
    art=text(67,22,ylabel,'tick','start')+text(435,265,xlabel,'tick','end')
    for v in (c,(c+d)/2,d):
        art+=line(xy(a,v),xy(b,v),'guide')+text(59,xy(a,v)[1]+4,fmt(v),'tick','end')
    for x in (a,(a+b)/2,b):
        art+=text(xy(x,c)[0],242,fmt(x),'tick')
    xs=[a+(b-a)*i/120 for i in range(121)]
    art+=path([xy(x,fn(x)) for x in xs],'curve')
    pos=xy(pick,fn(pick))
    return art+line(xy(pick,c),pos,'dash')+dot(pos,'hot',6)


def svg(art, title, decorative=False):
    art=art.replace('shell-GRADIENT','shell-'+sha256(title.encode()).hexdigest()[:12])
    acc='aria-hidden="true"' if decorative else f'role="img" aria-label="{escape(title,quote=True)}"'
    return f'<svg class="math-drawing" viewBox="0 0 480 280" {acc} focusable="false">{art}</svg>'
