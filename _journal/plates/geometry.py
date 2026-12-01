"""Geometric plates use affine coordinates or explicitly labelled projections."""
from itertools import combinations
from math import cos, sin, pi, sqrt, hypot, prod
from .drawing import experiments, Frame, plate, path, line, dot, text, graph, box, bars, ring


def domains():
    vs=[(96,212),(384,212),(240,68),(96,68)]
    plate('robin-ground-state-fixed-trapezoid','The corner of the fixed trapezoid','A fixed domain and its first corner mode',
          Frame('Domain','The four corners are (0,0), (2,0), (1,1) and (0,1). The same trapezoid is used for every boundary parameter.',path(vs,'area',True)+''.join(dot(v)+text(v[0],v[1]-12,s) for v,s in zip(vs,['(0,0)','(2,0)','(1,1)','(0,1)']))),
          Frame('Obtuse corner','The interior angle at (1,1) is 3π/4. Its first nonconstant Neumann angular exponent is π divided by this angle, or 4/3. The superlevel-set conclusion uses the coefficient analysis in the paper.',path(vs,'area',True)+path([vs[2]]+[(240+45*cos(t*pi/180),68+45*sin(t*pi/180)) for t in range(45,181,3)],'sector',True)+text(231,137,'3π/4')))
    for slug,gaussian in [('nonlinear-dirichlet-equality',False),('gaussian-dirichlet-equality',True)]:
        if gaussian:
            art=dot((240,140),'area',96)
            plate(slug,'A puncture and a slit','Connected open inputs, planar capacity examples',
                  Frame('Puncture','Removing the center of an open planar disk deletes a set of Sobolev capacity zero. The marked point is enlarged for visibility.',art+dot((240,140),'ring',5)),
                  Frame('Slit','A line segment of positive length inside the disk has positive capacity. The equality characterization distinguishes these two deletions even though both have area zero.',art+line((201,140),(280,140),'accent')))
        else:
            # A rounded convex domain, represented by circles (smooth inputs).
            plate(slug,'Homothetic domains under interpolation','Equality characterization, disk example',
                  *(Frame(f't = {t:g}',f'Disks of radii 1 and 2 have a Minkowski interpolant of radius 1 + t. At t = {t:g} its radius is {1+t:g}. Translations move the center by the same affine interpolation.',dot((153,150),'outline',52)+dot((309,130),'outline',104)+dot((153+156*t,150-20*t),'area',52*(1+t))) for t in (.25,.5,.75)))
    plate('fixed-sample-floor-count-coupling','Which samples become hull vertices?','Definition of the count Nₖ(n), four-point illustration',
          *(Frame(label,desc,path([(52,222),(428,222),(240,35)],'outline',True)+path(hull,'area',True)+line((52,222),(428,222),'accent')+''.join(dot(p,'hot' if p in hull else 'point',6) for p in pts))
            for label,pts,hull,desc in [
                ('Two vertices',[(170,145),(265,109),(240,161),(285,175)],[(52,222),(170,145),(265,109),(428,222)],'Adjoin the two endpoints of the floor to these four sample positions. Two sampled points lie strictly inside the hull and two become vertices.'),
                ('Three vertices',[(170,145),(265,109),(240,161),(350,165)],[(52,222),(170,145),(265,109),(350,165),(428,222)],'Moving the right-hand sample past the old hull produces a third sampled vertex. The theorem gives probability 7/60 of at least three in a triangle with four independent uniform samples.')]))
    x=[63*i/3200 for i in (0,15,28,39,48,55,60,63,64)]
    w=[a/1000 for a in (1000,1092,1167,1153,1047,869,642,392,194)]
    cap=[(100+178*a,140+sign*89*b) for sign,items in [(1,list(zip(x,w))),(-1,list(reversed(list(zip(x,w)))))] for a,b in items]
    plate('antunes-freitas-dirichlet-eigenvalue','The cap on the long strip','Polygonal witness, cap widths and smoothing argument',
          Frame('Cap profile','The cap begins at full width 1, widens to 1.167 and narrows to 0.194. Reflecting it supplies the cap at the opposite end of the long strip. The drawing shows the cap alone.',path(cap,'area',True)+line((73,140),(355,140),'dash')),
          Frame('Measured slices','The nine vertical slices mark the exact tabulated widths of the piecewise-linear cap. This is the polygonal precursor. The paper obtains an analytic boundary by approximation while retaining the strict inequality.',path(cap,'area',True)+''.join(line((100+178*a,140-89*b),(100+178*a,140+89*b),'accent' if b==max(w) else 'edge') for a,b in zip(x,w))))
    for slug,title in [('faifman-quotient-girth','Parallelograms at the girth minimum')]:
        plate(slug,title,'Sharp lower bound, equality family',
              *(Frame(label,'These centrally symmetric parallelograms are linear images of the square. Each is the unit ball of a normed plane with quotient girth 8 log 2.',path([(240+80*x+s*y,140+75*y) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]],'area',True)+line((90,140),(390,140),'guide')+dot((240,140),'point',3)) for label,s in [('Square',0),('Shear',35),('Larger shear',70)]))


def busemann():
    def P(z):return (231*z**6-315*z**4+105*z*z-5)/16
    def proj(t,h):
        r=sqrt(max(0,1-h*h));u,v=r*cos(t),r*sin(t)
        return (240+99*u,140-99*(.90*h+.43589*v))
    def latitude(h,front):
        segments=[]; r=sqrt(max(0,1-h*h)); pen=False
        for i in range(121):
            t=2*pi*i/120
            visible=.43589*h-.90*r*sin(t)>=0
            if visible!=front:
                pen=False;continue
            x,y=proj(t,h);segments.append(f"{'L' if pen else 'M'}{x:.2f},{y:.2f}");pen=True
        return ' '.join(segments)
    def sphere(h):
        art='<defs><radialGradient id="shell-GRADIENT" cx="32%" cy="23%" r="85%"><stop stop-color="#a3c4c6"/><stop offset=".46" stop-color="#668d99"/><stop offset=".88" stop-color="#315568"/><stop offset="1" stop-color="#234454"/></radialGradient></defs>'
        art+='<circle cx="240" cy="140" r="99" fill="url(#shell-GRADIENT)"/>'
        for z in (-.9,-.75,-.5,-.25,0,.25,.5,.75,.9):
            art+=f'<path d="{latitude(z,True)}" class="sphere-wire"/>'
        for t in (i*pi/8 for i in range(16)):
            coords=[]
            for j in range(91):
                a=-pi/2+pi*j/90
                if .43589*sin(a)-.90*cos(a)*sin(t)>=0:
                    coords.append(proj(t,sin(a)))
            if coords:art+=path(coords,'sphere-wire')
        art+=f'<path d="{latitude(h,False)}" class="latitude-back"/><path d="{latitude(h,True)}" class="latitude-front"/>'
        return art+dot(proj(-pi/2,h),'latitude-dot',4.8)
    experiments['busemann-self-area']={'type':'latitude'}
    plate('busemann-self-area','Where the sphere is perturbed','Explicit radial family, dimension three',
          *(Frame(label,f'At height u₃ = {h:g}, the radial change divided by t is P₆(u₃) = {P(h):.5g}. The highlighted latitude is on the unit reference sphere. The strict self-area inequality holds for 0 < |t| ≤ 10⁻¹².',sphere(h)) for label,h in [('Equator',0),('Middle latitude',.5),('Pole',1)]),
          Frame('Choose a height','Move the highlighted latitude. The readout gives the signed radial change per unit t. For positive t, a negative value moves the surface inward.',sphere(.5)))


def facets():
    def coord(i,j):return (83+61*i+30.5*j,235-41*j)
    es=[((i,j),(i+di,j+dj)) for i in range(6) for j in range(6-i) for di,dj in [(1,0),(0,1),(-1,1)] if 0<=i+di and i+di+j+dj<=5]
    assert len(es)==45
    def facet(active):
        return path([coord(0,0),coord(5,0),coord(0,5)],'area',True)+''.join(line(coord(*a),coord(*b),'edge') for a,b in es)+''.join(path([coord(*p) for p in f],'sector',True) for f in active)
    up=[[(i,j),(i+1,j),(i,j+1)] for i in range(5) for j in range(5-i)]
    down=[[(i+1,j),(i,j+1),(i+1,j+1)] for i in range(4) for j in range(4-i)]
    plate('fivefold-dilation-boundaries','Twenty-five triangles on each facet','Standard boundary triangulation of the fifth dilate',
          Frame('Upward faces','Fifteen small triangles have the orientation of the whole face. The five equal subdivisions along each side determine the grid.',facet(up)),
          Frame('Inverted faces','Ten inverted triangles fill the remaining gaps. The prescribed boundary is the same from either tetrahedron on a shared face.',facet(down)))
    plate('discrete-covering-radii','The terminal covering minima','Standard terminal simplex, theorem on covering minima',
          *(Frame(f'd = {d}',f'In dimension {d}, the i-th covering minimum of the standard terminal simplex equals i/2. The last value, {d/2:g}, is its covering radius.',bars([(i,i/2) for i in range(1,d+1)],d,unit='covering minimum',maxima=4)) for d in (3,5,8)))
    def tetra(u):
        f=u*(u+1);last=f*(f+1)
        intercepts=((u+1)/u,(f+1)/u,2*last/u)
        pts=[(110,184),(368,216),(283,145),(165,48)]
        art=path([pts[i] for i in (0,2,3)],'area',True)+path([pts[i] for i in (0,1,3)],'sector',True)+graph(pts,list(combinations(range(4),2)))
        art+=text(101,205,'0')+text(373,241,f'{u+1}/{u}')+text(316,140,f'{f+1}/{u}')+text(165,32,f'{intercepts[2]:g}')
        return Frame(f'u = {u}',f'The axis intercepts are ({u+1})/{u}, ({f+1})/{u} and {intercepts[2]:g} for one interior lattice point in dimension three. The axes are scaled separately to keep all three intercepts legible.',art)
    plate('vertex-denominator-volume-bounds','The equality simplex at one interior point','Sharp volume theorem, d = 3 and k = 1',*(tetra(u) for u in (3,4,5)))
    base=[(74,209),(385,218),(274,57)]
    frames=[]
    for k in (1,2,4):
        pts=[tuple(sum(w*p[c] for w,p in zip((a,b,k-a-b),base))/k for c in (0,1)) for a in range(k+1) for b in range(k-a+1)]
        frames.append(Frame(f'k = {k}',f'Average {k} choices, allowing repetitions, from the three triangle vertices. There are {len(pts)} distinct averages in their convex hull. This finite example illustrates Minkowski averaging. The sharp simultaneous-equality construction is given in the paper.',path(base,'outline',True)+''.join(dot(p,'hot',5) for p in pts)))
    plate('sharp-hausdorff-convexification','Averages of three vertices','Illustration of the k-fold Minkowski average',*frames)
    # Scale an equilateral triangle into the viewport.
    tri=[(120,231),(360,231),(240,231-120*sqrt(3))]
    center=tuple(sum(p[j] for p in tri)/3 for j in (0,1))
    apex=tri[2]; targets=[(200,231),(280,231)]
    plate('nandakumar-endpoint-relocation','Moving a trisection to the boundary','Equal-area relocation, equilateral example',
          Frame('Interior fan','Join the centroid to the three vertices of an equilateral triangle of side 1. Each region has one third of the area. The total internal cut length is √3.',path(tri,'area',True)+''.join(line(center,p,'accent') for p in tri)+dot(center,'hot',5)),
          Frame('Endpoint fan','From the top vertex, cut to the two trisection points on the opposite side. The same areas now need total cut length 2√7/3, which exceeds √3. Each cut contributes twice to the sum of perimeters.',path(tri,'area',True)+''.join(line(apex,p,'accent') for p in targets)+dot(apex,'hot',5)))


def polygon_max():
    corners=[(0,0),(1,0),(1,1),(0,1)]
    def hull(points):
        p=sorted(set(points))
        def half(seq):
            stack=[]
            for v in seq:
                while len(stack)>=2:
                    a,b=stack[-2:]
                    if (b[0]-a[0])*(v[1]-a[1])>(b[1]-a[1])*(v[0]-a[0])+1e-12:break
                    stack.pop()
                stack.append(v)
            return stack
        return half(p)[:-1]+half(p[::-1])[:-1]
    def area(v):return abs(sum(x*b-y*a for (x,y),(a,b) in zip(v,v[1:]+v[:1])))/2
    def perimeter(v):return sum(hypot(x-a,y-b) for (x,y),(a,b) in zip(v,v[1:]+v[:1]))
    def best(A):
        candidates=[]
        for size in (2,3,4):
            for subset in combinations(corners,size):
                for a,b in zip(corners,corners[1:]+corners[:1]):
                    start,end=[area(hull([*subset,x])) for x in (a,b)]
                    if start==end:continue
                    t=(A-start)/(end-start)
                    if 0<=t<=1:
                        v=hull([*subset,tuple(x*(1-t)+y*t for x,y in zip(a,b))])
                        assert abs(area(v)-A)<1e-10
                        candidates.append(v)
        longest=max(perimeter(v) for v in candidates)
        return next(v for v in candidates if longest-perimeter(v)<1e-11)
    xy=lambda p:(143+194*p[0],237-194*p[1])
    frames=[]
    for A,label in [(.25,'¼'),(.375,'⅜'),(.75,'¾')]:
        shape=best(A);extra=next(p for p in shape if p not in corners)
        art=path([xy(p) for p in corners],'outline',True)+path([xy(p) for p in shape],'area',True)+''.join(dot(xy(p),'point') for p in shape)+dot(xy(extra),'hot',7)
        frames.append(Frame(f'Area {label}',f'In the unit square, one maximizing hull at area {label} has perimeter {perimeter(shape):.4f} (rounded). Its marked vertex is the only one inside a container side. The hull is selected by comparing all corner-and-side candidates.',art))
    frames.append(Frame('Set the area','Move the side vertex by changing the prescribed area. The drawing gives one maximizing hull for each area, including the half-square triangle.',frames[0].art))
    samples=[]
    for percent in range(1,100):
        v=best(percent/100)
        samples.append({'vertices':[xy(p) for p in v], 'perimeter':round(perimeter(v),6)})
    experiments['polygon-perimeter']={'type':'area','samples':samples}
    plate('polygon-perimeter','The moving vertex of a maximizing polygon','Polygon theorem, finite candidate comparison in a unit square',*frames)


def lattices():
    p=5;initial={(x,y) for x in range(p) for y in (0,1)}|{(2,2)}
    xy=lambda x,y:(135+52*x,238-47*y)
    sums={((a+c)%p,(b+d)%p) for (a,b),(c,d) in combinations(initial,2)}
    assert len(initial)==11 and len(sums)==20
    def field(active):
        return ''.join(line(xy(i,0),xy(i,4),'guide')+line(xy(0,i),xy(4,i),'guide') for i in range(p))+''.join(dot(xy(x,y),'hot' if (x,y) in active else 'ghost',6 if (x,y) in active else 3) for x in range(p) for y in range(p))
    experiments['terkel-restricted-pair-sums']={'type':'pair','points':sorted(initial)}
    plate('terkel-restricted-pair-sums','Eleven points, twenty restricted sums','Equality configuration in the plane over the five-element field',
          Frame('Input set','Two complete parallel lines and the point (2,2) give 11 points of the plane over 𝔽₅. Columns and rows are indexed from 0 to 4, starting at the lower left.',field(initial)),
          Frame('Distinct sums','Add each pair of different input points coordinatewise modulo five. Exactly four full rows occur, giving the sharp minimum 4p = 20.',field(sums)),
          Frame('Add two points','Choose two different points from the eleven-point input. The two rings mark the addends. The cross marks their sum modulo five.',field(initial)))
    pts=ring(6)
    frames=[]
    for tup in ((0,1,2),(0,1,4),(1,3,5)):
        mean=tuple(sum(pts[i][j] for i in tup)/3 for j in (0,1))
        art=path(pts,'outline',True)+path([pts[i] for i in tup],'area',True)+graph(pts,[],[],range(6),10)+dot(mean,'hot',7)
        frames.append(Frame('·'.join(map(str,tup)),f'The marked interior point is the average of vertices {", ".join(map(str,tup))}. This regular hexagon illustrates the operation. The paper uses a different construction to put quadratically many triple barycentres in convex position.',art))
    plate('planar-triple-barycentres','The center of a chosen triple','Triple-barycentre definition, regular-hexagon illustration',*frames)
    plate('continuous-antichain-equality','Projecting a diagonal antichain','Deficit identity in the two-dimensional cube',
          *(Frame(label,caption,path([(145,45),(335,45),(335,235),(145,235)],'outline',True)+line((145,45),(335,235),'curve')+line(*ends,'accent'))
            for label,ends,caption in [('Horizontal',[(145,235),(335,235)],'In the unit square the descending diagonal meets almost every vertical line once. Its horizontal projection has length one.'),('Vertical',[(145,235),(145,45)],'Its vertical projection also has length one. The diagonal itself has length √2, so the deficit is 2 − √2. Its normal has two nonzero coordinates.')]))
    seed=[(0,0),(1,0),(0,1),(1,1)]
    cv=lambda p:(132+215*p[0],232-185*p[1])
    parent=(.4,.6);children=[(0,.6),(1,.6)]
    for slug in ['triangular-and-directional-hulls']:
        plate(slug,'Two coordinate splittings in the central cell','Quadric example with four zero-height corner seeds',
              Frame('Horizontal split','At height zero, split (0.4, 0.6) between the left and right sides at the same y-coordinate, with weights 0.6 and 0.4.',path([cv(seed[i]) for i in (0,1,3,2)],'outline',True)+line(*map(cv,children),'accent')+''.join(dot(cv(p)) for p in seed+children)+dot(cv(parent),'hot',6)),
              Frame('Vertical splits','Split each side point between its two endpoints. The four corner masses, in bottom-left, bottom-right, top-left, top-right order, are 0.24, 0.16, 0.36 and 0.24.',path([cv(seed[i]) for i in (0,1,3,2)],'outline',True)+line(cv(seed[0]),cv(seed[2]),'accent')+line(cv(seed[1]),cv(seed[3]),'accent')+''.join(dot(cv(p),'hot',r) for p,r in zip(seed,(8,6,10,8)))))


domains()
busemann()
facets()
polygon_max()
lattices()
