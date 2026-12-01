"""Witnesses, parameter regions and exact small members of published families."""
from itertools import combinations, product
from math import atan, cos, pi, sin, sqrt
from .drawing import Frame, plate, ring, graph, line, dot, text, box, path, matrix, bars


def graphs():
    def endpoints(perm,mask):
        pts=[(80+80*i,y) for y in (72,208) for i in range(5)]
        es=[(perm[j],j+5) for j in mask]
        art=graph(pts,es,es,list(range(5))*2,10)
        return art+text(40,77,'f','label')+text(40,213,'h','label')
    plate('bounded-width-pcp-routing','Binding the masked endpoints','The relation Rₐ with five labeled positions',
          Frame('Full mask','Each lower position j is bound to the indicated source position a(j). This example reads the five source positions in order 2, 4, 1, 0, 3.',endpoints([2,4,1,0,3],range(5))),
          Frame('Three positions','Restrict the mask to positions 0, 2 and 3. Only these output equalities are required. The drawing gives the endpoint relation whose exact realization is measured in the bounded-width model.',endpoints([2,4,1,0,3],[0,2,3])))
    vs=[(110+86*i,y) for y in (70,207) for i in range(4)]
    es=[(i,j+4) for i in range(4) for j in range(4) if i!=j]
    plate('all-size-bipartite-ramanujan-graphs','Doubling a graph into two parts','Bipartite double construction, illustrated with K₄',
          Frame('Across the copies','A vertex in one copy of K₄ joins the three neighbors of its counterpart in the other copy. The highlighted star shows the rule for vertex zero.',graph(vs,es,es[:3],list(range(4))*2,10)),
          Frame('Missing diagonal','The four corresponding pairs are the only missing edges of K₄,₄. Bipartite complementation leaves a perfect matching. This small double illustrates the operations used in the large-part-size theorem.',graph(vs,[(i,i+4) for i in range(4)],[(i,i+4) for i in range(4)],list(range(4))*2,10)))
    vs=ring(15)
    frames=[]
    for length in (3,5,15):
        step=15//length
        edges=[(i,(i+step)%15) for i in range(15)]
        cycle=[(i,(i+step)%15) for i in range(0,15,step)]
        art=graph(vs,edges,cycle,range(15),9)
        frames.append(Frame(f'Length {length}',f'On residues modulo 15, stepping forward by {step} gives {step} directed cycle'+('s' if step>1 else '')+f' of length {length}. One cycle is highlighted, followed in increasing modular steps. This is a single spanning factor of the type used in the spectra.',art))
    plate('directed-hamilton-waterloo-three-pairs','Three cycle lengths on the same fifteen labels','Illustrative spanning factors, order 15',*frames)
    def mul(a,b):
        return (a if b&1 else 0)^(((a<<1)^(7 if a&2 else 0)) if b&2 else 0)
    vectors=[v for v in product(range(4),repeat=2) if any(v)]
    edges=[(i,j) for i,j in combinations(range(15),2) if mul(vectors[i][0],vectors[j][1])^mul(vectors[i][1],vectors[j][0])==1]
    assert len(edges)==30 and all(sum(i in e for e in edges)==4 for i in range(15))
    tri=next((a,b,c) for a,b,c in combinations(range(15),3) if all(e in edges for e in [(a,b),(a,c),(b,c)]))
    plate('verstraete-independent-set-counts','The first symplectic graph in the family','Construction G(q,m) at q = 4 and m = 1',
          Frame('A neighborhood','The 15 vertices are the nonzero vectors of 𝔽₄². A pair is adjacent when its alternating product is one. Exactly four vertices meet the highlighted vertex.',graph(vs,edges,[e for e in edges if 0 in e])),
          Frame('A triangle','Each pair of the three marked vertices has alternating product one. This small graph illustrates the construction; the vanishing-density violation requires the asymptotic regime in the theorem.',graph(vs,edges,list(combinations(tri,2)))))
    intervals=[(2,2.5),(sqrt(8),3),(sqrt(12),3.5)]
    x=lambda v:55+222*(v-2)
    art=line((55,150),(445,150),'edge')
    for a,b in intervals:art+=line((x(a),150),(x(b),150),'curve')+dot((x(a),150),'hot',5)+dot((x(b),150),'ring',5)
    for v,s,y in [(2,'2',185),(2.5,'5/2',120),(sqrt(8),'2√2',185),(3,'3',120),(sqrt(12),'2√3',185),(3.5,'7/2',120)]:
        art+=text(x(v),y,s,'tick')
    plate('spectral-moore-bipartiteness','Three half-open intervals force bipartiteness','Fixed-θ classification at the spectral Moore order',
          *(Frame(label,detail,art+dot((x(p),150),'marker',10)) for p,label,detail in [
              (2.3,'Interior','At θ = 2.3, sufficiently large degrees force bipartiteness at the specified order. A solid endpoint belongs to its interval.'),
              (2.5,'Open endpoint','At θ = 5/2 the first interval stops. Nonbipartite examples exist at unbounded degrees. Hollow endpoints are excluded.'),
              (sqrt(8),'Closed endpoint','At θ = 2√2 the second interval begins and eventual forced bipartiteness returns. The full classification applies to every fixed θ ≥ 2.')]))


def geometric_models():
    vs=[(240,43),(338,141),(240,239),(142,141)]
    plate('type-b-simplex-dissections','A diamond split into two index-two triangles','Type-B dissection, planar example with one input polytope',
          *(Frame(label,'The diamond has vertices ±e₁ and ±e₂. Each half has normalized area two. Its edge differences generate the points whose coordinate sum is even, a lattice containing 2ℤ².',path(vs,'outline',True)+path([vs[i] for i in inds],'area',True)+graph(vs,[],radius=5)+dot((240,141),'ghost',4)) for label,inds in [('Upper simplex',(0,1,3)),('Lower simplex',(1,2,3))]))
    # z=1, x3=x4=x5=0. The two distinct restrictions are x1>0 and x1+.01x2>0.
    delta=atan(.01)
    def clipped(cut):
        start=-pi/2+(delta if cut else 0)
        arc=[(240+101*cos(t),143-101*sin(t)) for t in [start+(pi/2-start)*i/150 for i in range(151)]]
        return dot((240,143),'outline',101)+path([(240,143),*arc],'area',True)+line((240,42),(240,244),'dash')+line((240,143),arc[0],'accent')
    plate('hyperbolic-polycon-monotonicity','A slice through the five-dimensional example','Counterexample, chart z = 1 with x₃ = x₄ = x₅ = 0',
          Frame('First cut','Setting the last three coordinates to zero leaves the open disk x₁² + x₂² < 1. The first half-space x₁ > 0 selects its right half.',clipped(False)),
          Frame('Second cut','The condition x₁ + x₂/100 > 0 trims a wedge of angle arctan(1/100) from the lower half. The cut is shown at its true angle. The failure of complete monotonicity concerns the full five-dimensional geometry.',clipped(True)))
    rows=[(6,40,46),(10,126,148),(12,165,187),(14,260,306),(15,280,323),(18,442,521),(20,456,505),(30,1015,1105)]
    plate('affine-baer-exterior-moment-band','How far the exterior test extends the band','Table of sufficient endpoints Uₘ and Vₘ',
          *(Frame(f'm = {m}',f'The simpler test ends at Uₘ = {u}. The exterior moment test reaches Vₘ = {v}, adding {v-u} integer parameter values to the tested range. The theorem still requires an odd prime power q in the band.',bars([('Uₘ',u),('Vₘ',v)],'Vₘ',unit='sufficient endpoint')) for m,u,v in (rows[0],rows[3],rows[-1])))
    def blocks(focus):
        art=''
        for n in range(1,64):
            row,col=divmod(n,8);active=(n<16)==focus
            art+=dot((134+31*col,34+30*row),'hot' if active else 'ghost',7 if active else 4)
        return art
    plate('binary-q-fano-sections','A four-dimensional focal span','The extremal abstract section from Kurz’s Appendix B',
          Frame('Focal points','In the extremal abstract section, 15 focal points span a four-dimensional vector subspace. Choose a basis for that span first. Its 15 nonzero vectors are highlighted in the six-bit listing; the zero vector is omitted.',blocks(True)),
          Frame('Complement','The remaining 48 nonzero vectors of the hyperplane are nonfocal. The section example does not establish the existence of a full binary q-Fano plane.',blocks(False)))


def algebra():
    plate('order-two-effective-dilates','Making a fixed point by addition','Proof for dilates of Clarke’s Example 5.6',
          *(Frame(f'{m}P',desc,matrix([v,v],[(0,i) for i in range(3)],cell=59)) for m,v,desc in [
              (2,[1,0,0],'The point (1,0,0 | 1,0,0) lies in 2P. Swapping the two displayed coordinate blocks fixes it.'),
              (3,[1,1,1],'The paper’s convex combination gives (1,1,1 | 1,1,1) in 3P. This supplies the missing odd generator.'),
              (5,[2,1,1],'Add the two fixed points to obtain (2,1,1 | 2,1,1) in 5P. Every integer m ≥ 2 is a nonnegative combination of two and three.')]))
    frames=[]
    for n in (2,3,4):
        mods=[m for m in range(1,17,2)]; good=[m for m in mods if (m-1)%(2**n)==0]
        art=matrix([mods],[(0,i) for i,m in enumerate(mods) if m in good],cell=46)
        frames.append(Frame(f'Rank {n}',f'For odd m, a set extension requires 2^{n} to divide m − 1. Among these odd moduli from 1 to 15, '+', '.join(map(str,good))+' pass this necessary test. The complex linear representation extends for every modulus.',art))
    plate('type-b-parking-extension','A divisibility test for set extensions','Necessary condition for odd modulus at fixed rank',*frames)
    # Rows are the four exact cosets for j=0. Each column is a point of D₆.
    points=list(product(range(2),range(2),range(3)))
    predicates=[lambda x,e,z:x==0,lambda x,e,z:x==(1+e)%2,lambda x,e,z:z==0,lambda x,e,z:z==e]
    sets=[{p for p in points if f(*p)} for f in predicates]
    assert not set.intersection(*sets)
    frames=[]
    for skip in (None,0,1,2,3):
        surviving=set.intersection(*(s for i,s in enumerate(sets) if i!=skip))
        if skip is not None:assert len(surviving)==1
        art=''
        for i,row in enumerate(sets):
            for j,p in enumerate(points):
                q=(73+j*30.5,64+i*46)
                if i==skip:art+=dot(q,'ghost',3)
                else:art+=dot(q,'hot' if p in surviving else 'point' if p in row else 'ghost',7 if p in row else 3)
            art+=text(43,70+i*46,i+1,'tick')
        label='All four' if skip is None else f'Omit {skip+1}'
        desc='Rows are the four cosets in the paper’s dihedral subgroup of SO(3). Columns are its twelve elements. No column is present in every row.' if skip is None else f'Drop row {skip+1}. The highlighted column lies in the other three cosets, with coordinates (x,e,z) = {next(iter(surviving))}. This shows that every three meet.'
        frames.append(Frame(label,desc,art))
    plate('rotation-group-helly','Four cosets with empty intersection','SO(3) lower bound, j = 0',*frames)
    frames=[]
    for chosen in ((2,),(2,4),(3,4,6)):
        art=line((66,144),(416,144),'guide')
        for i in range(1,8):
            x=69+(i-1)*56;mark='−' if i in chosen else '·'
            art+=dot((x,144),'hot' if i in chosen else 'ghost',12 if i in chosen else 4)
            if i in chosen:art+=text(x,144,mark,'node-text')
            art+=text(x,177,i,'tick')
        frames.append(Frame('{'+', '.join(map(str,chosen))+'}','The marked indices are the requested negative internal determinants. The theorem realizes precisely this negative set over every finite field with sufficiently high prescribed degree. The marks encode signs alone. The subsequent first-index result is linked below.',art))
    plate('prescribed-turan-sign-patterns','Prescribing where log-concavity fails','Negative determinant sets at internal indices two and above',*frames)


graphs()
geometric_models()
algebra()
