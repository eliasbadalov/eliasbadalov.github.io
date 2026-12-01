"""Explicit graphs, incidences and routes from the public manuscripts."""
from itertools import combinations
from .drawing import experiments, Frame, plate, ring, graph, line, dot, text, matrix, path


def shortest_paths():
    vertices=[(110,141),(166,55),(275,70),(348,140),(279,215),(222,126),(164,218)]
    weights={'12':40,'16':41,'15':80,'17':80,'23':50,'36':50,'45':90,'47':90,'34':-30}
    edges=[(int(k[0])-1,int(k[1])-1) for k in weights]
    def route(word):
        return [(int(a)-1,int(b)-1) for a,b in zip(word,word[1:])]
    def cost(word):
        return sum(weights[''.join(sorted([a,b]))] for a,b in zip(word,word[1:]))
    frames=[]
    for chosen,other in [('2345','215'),('6347','617'),('216','236'),('517','547')]:
        total,alt=cost(chosen),cost(other)
        assert total<alt
        title=' → '.join([chosen[0],chosen[-1]])
        caption=f'Follow {"–".join(chosen)}. Its weight is {total}, below the {alt} on {"–".join(other)}. Adding the four strict comparisons cancels every weight except twice the weight of edge 3–4.'
        art=graph(vertices,edges,route(chosen),range(1,8),12)
        for code,weight in weights.items():
            a,b=(vertices[int(ch)-1] for ch in code)
            art+=text((a[0]+b[0])/2,(a[1]+b[1])/2-6,weight,'edge-weight')
        frames.append(Frame(title,caption,art))
    paths={}
    def visit(word):
        start,end=word[0],word[-1]
        if start<end:
            key=start+end; paths.setdefault(key,[]).append((cost(word),word))
        for a in '1234567':
            if a not in word and ''.join(sorted((end,a))) in weights:visit(word+a)
    for a in '1234567':visit(a)
    routes={}
    for pair,choices in paths.items():
        choices.sort()
        assert len(choices)==1 or choices[0][0]<choices[1][0]
        routes[pair]=choices[0]
    assert len(routes)==21
    experiments['signed-shortest-paths']={'type':'route','vertices':vertices,'edges':weights,'routes':routes}
    frames.append(Frame('Choose endpoints','Choose any two vertices. The highlighted route is the unique shortest simple path for the nine displayed weights.',frames[0].art))
    plate('signed-shortest-paths','Four routes force a negative edge','Seven-vertex witness and path comparisons',*frames)


def decagons():
    omissions='03 04 07 14 16 17 26 27 29 36 39 48 49 58 59'.split()
    edges=[(i,j) for i,j in combinations(range(10),2) if f'{i}{j}' not in omissions]
    short=[(a,b) for a,b in edges if min(b-a,10-b+a)<=2]
    long=[e for e in edges if e not in short]
    assert len(edges)==30 and len(short)==20 and len(long)==10
    vertices=ring(10)
    def art(es,hi):return graph(vertices,es,hi,range(10),10)
    plate('decagon-moment-curve-rigidity','Thirty bars on ten labels','Theorem 1, graph T',
          Frame('Short edges','The ten sides and ten diagonals of cyclic length two occur in every two-triangulation of a decagon.',art(short,[])),
          Frame('Complete graph T','The ten highlighted diagonals complete T. This is the cyclic edge diagram. The rank loss occurs at a placement in four dimensions on the moment curve.',art(edges,long)))
    out_codes='05 06 15 18 25 28 37 38 47 69'.split()
    in_codes='16 59 03 29 14 03 48 27 36 07'.split()
    flips=[(tuple(map(int,a)),tuple(map(int,b))) for a,b in zip(out_codes,in_codes)]
    experiments['decagon-pfaffian-fold']={'type':'flip','vertices':vertices,'base':edges,
        'flips':list(zip(out_codes,in_codes,'+− −+ −+ +− −+ −+ −+ −+ +− −+'.split()))}
    for out,inc in flips:assert out in long and inc not in edges
    out,inc=flips[0]
    plate('decagon-pfaffian-fold','A flip across a common ridge','Decagon flip table, exchange 05 → 16',
          Frame('Before the flip','Edge 0–5 belongs to the first basis. The other 29 edges stay in place through the exchange.',art(edges,[out])),
          Frame('After the flip','Edge 1–6 completes the neighboring basis. The paper’s signed row relation puts both exchanged rows on the same side modulo the common ridge at the specified four-dimensional placement.',art([x for x in edges if x!=out]+[inc],[inc])),
          Frame('Choose a flip','Select one of the ten diagonals of T and exchange it. The signs refer to coefficients of the dropped and inserted rows in the same dependence relation.',art(edges,[out])))


def cylinders():
    coords=[(0,2),(1,1),(2,1),(1,3),(2,3),(3,2),(4,2),(6,2),(0,6),(4,6),(6,6),(8,2),(8,6)]
    vs=[(42+49*x,232-30*y) for x,y in coords]
    es=[(0,1),(1,2),(2,5),(0,3),(3,4),(4,5),(5,6),(6,7),(7,11),(8,9),(9,10),(10,12),(6,10),(10,11)]
    frames=[]
    for title,indices,desc in [
        ('Upper lane',[9,10,11],'The upper cycle advances one period from A to its next copy. All arrows in the strip run from left to right.'),
        ('Lower branch',[0,1,2,6,7,8],'One lower cycle follows the branch through a and a′ before returning to the next copy of s. The other branch passes through b and b′.'),
        ('Connector',[0,1,2,6,12,13],'The connector from c to C lets a lower branch visit the upper lane before returning to s. The endpoint choice in the paper leaves no disjoint two-path term after period zero.')]:
        art=graph(vs,es,[es[i] for i in indices],radius=5)
        for j,name in enumerate(['s','a','a′','b','b′','m','c','d','A','B','C','s₁','A₁']):
            x,y=vs[j];art+=text(x,y+(23 if j in (1,2,5,6,7,11) else -14),name)
        frames.append(Frame(title,desc,art))
    plate('cylindrical-network-endpoint-minimality','One period of the eleven-vertex network','A periodic straight-line network, edges 1–14',*frames)


def systems():
    # Every translated block is a block of the named exceptional cyclic system.
    seeds=[(0,1,10),(0,2,6),(0,3,8),(0,7,14)]
    blocks={tuple(sorted((x+s)%21 for x in b)) for b in seeds for s in range(21)}
    assert len(blocks)==70 and len({p for b in blocks for p in combinations(b,2)})==210
    frames=[]
    for base in seeds:
        pts=ring(21); art=''
        for r in range(21):
            triple=[pts[(j+r)%21] for j in base]
            art+=path(triple,'faint',True)
        art+=path([pts[j] for j in base],'area',True)
        for i,p in enumerate(pts):
            art+=dot(p,'hot' if i in base else 'point',5 if i in base else 3)
            if i in base:art+=text(240+(p[0]-240)*1.17,144+(p[1]-140)*1.17,i)
        size=len({tuple(sorted((x+s)%21 for x in base)) for s in range(21)})
        frames.append(Frame('·'.join(map(str,base)),f'Translate the highlighted triple modulo 21. This orbit contains {size} distinct blocks. The four orbits together give all 70 blocks of C1, the exceptional order-21 system.',art))
    plate('cyclic-steiner-flows','The four orbits of C1','Main theorem, exceptional cyclic system on ℤ/21',*frames)
    pts=ring(7)
    fano=[tuple(sorted((x+i)%7 for x in (0,1,3))) for i in range(7)]
    assert len({p for b in fano for p in combinations(b,2)})==21
    plate('gyarfas-steiner-triple-systems','Seven translates, one triple per pair','Order-seven illustration of a Steiner triple system',
          *(Frame('Shift '+str(i),f'Adding {i} modulo seven gives the block {{{", ".join(map(str,b))}}}. The seven translates of {{0, 1, 3}} cover the 21 unordered pairs exactly once. At order seven the extremal hole size in the paper is one.',graph(pts,[],[],range(7),11)+path([pts[j] for j in b],'accent',True)+''.join(dot(pts[j],'hot',11)+text(*pts[j],j,'node-text') for j in b)) for i,b in enumerate(fano)))


def outerplanar():
    fan=[(240,40)]+[(48+64*i,211+12*(i-3)**2*-0.38) for i in range(7)]
    es=[(0,i) for i in range(1,8)]+[(i,i+1) for i in range(1,7)]
    pts=[(43+55*i,175 if i%2 else 95) for i in range(8)]
    ladder=[(65+62*i,140) for i in range(6)]+[(65+62*i,65 if i%2 else 214) for i in range(6)]
    ledges=[(i,i+1) for i in range(5)]+[(6+i,j) for i in range(6) for j in (i-1,i,i+1) if 0<=j<6]
    plate('all-target-outerplanar-unavoidability','Three hosts test an arbitrary target','Infinite host criterion, finite windows',
          Frame('Fan','A single vertex meets every vertex of a path. The theorem asks for an ordinary subgraph embedding into the infinite version of each host.',graph(fan,es,es[:7])),
          Frame('Path square','The vertices occur in path order from left to right. Distance-two edges join successive vertices on each of the two horizontal rails.',graph(pts,[(i,i+j) for j in (1,2) for i in range(8-j)],[(i,i+2) for i in range(6)])),
          Frame('Alternating ladder','The independent outer vertices each meet three consecutive spine vertices, except where this finite window ends.',graph(ladder,ledges,[(8,1),(8,2),(8,3)])))
    vs=[(85,70),(85,210),(170,140),(240,140),(310,140),(394,70),(394,210)]
    es=[(0,2),(1,2),(2,3),(3,4),(4,5),(4,6)]
    plate('unavoidable-outerplanar-graphs','Two branching vertices in a tree','Tree classification, two vertices of degree three',
          Frame('Adjacent forks','Two degree-three vertices joined by an edge fall in the unavoidable class. The four peripheral paths may have arbitrary lengths.',graph(vs,[(0,2),(1,2),(2,4),(4,5),(4,6)],[(2,4)]).replace(dot(vs[3],radius=4),'')),
          Frame('One subdivision','Insert one vertex between the two forks. Their distance is two, which still satisfies the classification.',graph(vs,es,[(2,3),(3,4)])))
    vs=[(105,75),(105,205),(190,140),(286,140),(382,57),(404,140),(382,222)]
    es=[(0,2),(1,2),(2,3),(3,4),(3,5),(3,6)]
    plate('q47-outerplanar-double-star','The forbidden double star','Definition of S₂,₃ and the exact edge bound',
          Frame('Two leaves','The first central vertex has two pendant neighbors and the shared central edge.',graph(vs,es,es[:3])),
          Frame('Three leaves','The other central vertex has three pendant neighbors. It is the entire seven-vertex tree that the host must avoid as a subgraph.',graph(vs,es,es[2:])))


def other_graphs():
    ps=ring(6,240,140,100); hubs=[(205,122),(275,158)]
    es=[(i,(i+1)%6) for i in range(6)]+[(i,j) for i in range(6) for j in (6,7)]
    plate('removable-four-edge-matchings','The two exceptional cycle joins','Main theorem, exceptions at order eight',
        Frame('Separate hubs','Join both extra vertices to every vertex of C₆. Leaving the hubs nonadjacent gives C₆ ∨ 2K₁.',graph(ps+hubs,es)),
        Frame('Adjacent hubs','Adding the edge between the hubs gives C₆ ∨ K₂. Both joins are excluded from the removable-matching conclusion.',graph(ps+hubs,es+[(6,7)],[(6,7)])))
    vs=[(140,58+78*i) for i in range(3)]+[(340,58+78*i) for i in range(3)]
    es=[(i,j) for i in range(3) for j in range(3,6)]
    plate('graph-coupon-extremizers','One component of the extremal graph','Extremal family at degree three',
          *(Frame(f'Vertex {i+1}',f'This vertex meets all three opposite vertices. Each K₃,₃ component has six vertices and nine edges. For sufficiently large orders divisible by six, the degree-three maximizer is a disjoint union of these components.',graph(vs,es,[(i,j) for j in range(3,6)])) for i in range(3)))
    vs=ring(9); core=list(combinations(range(8),2))
    plate('clique-factors','A clique of eight and a ninth vertex','Largest two radii at k = m = 3',
          Frame('Maximizer','Join the ninth vertex to one vertex of K₈. Its degree is one, so it lies in no triangle. This is J₁ at n = 9.',graph(vs,core+[(7,8)],[(7,8)])),
          Frame('Runner-up','Remove that last edge. K₈ together with an isolated vertex is J₀, the unique runner-up at these parameters.',graph(vs,core)))
    vs=ring(6); es=[(i,(i+1)%6) for i in range(6)]
    plate('maximal-triangle-free-minimum-degree','The neighborhood test on a tight hexagon','Definition of the tight-hexagon branch',
          *(Frame(f'Vertex {i}',f'Vertex {i} sees its two neighbors on the induced hexagon. In the tight-hexagon branch every vertex outside the cycle must also have exactly two neighbors on it. Only the distinguished cycle is drawn.',graph(vs,es,[(i,(i-1)%6),(i,(i+1)%6)],range(6),11)) for i in (0,2,4)))
    vs=ring(4); es=list(combinations(range(4),2))
    plate('fractional-triangle-hitting-time','Half a unit on each face of K₄','Example of a fractional triangle decomposition',
          *(Frame(f'Edge 0–{j}',f'Exactly two of the four triangles contain edge 0–{j}. Weighting every triangle by ½ gives total weight one on every edge. The random-process theorem concerns the first step of full edge coverage with high probability.', ''.join(path([vs[k] for k in face],'area',True) for face in combinations(range(4),3) if 0 in face and j in face)+graph(vs,es,[(0,j)],range(4),10)) for j in (1,2,3)))
    vs=ring(5,232,142); es=list(combinations(range(4),2))+[(3,4)]
    plate('ramsey-equivalence-of-trees','Adjoining one edge to a clique','The comparison between Kₜ and Kₜ⁺',
          Frame('Clique','K₄ is shown as a small instance of the clique target.',graph(vs[:4],es[:-1])),
          Frame('Pendant edge','Attach a new vertex by a single edge. The classification concerns which trees give the same asymmetric Ramsey class for the two targets at all sufficiently large clique orders.',graph(vs,es,[(3,4)])))
    vs=ring(6,240,140); es=list(combinations(range(6),2))
    matchings=[[(0,1),(2,3),(4,5)],[(0,2),(1,4),(3,5)],[(0,4),(1,3),(2,5)]]
    plate('orbit-designs-perfect-matchings','A relabeling orbit of perfect matchings','Perfect-matching application, six-label illustration',
          *(Frame(f'Matching {i+1}','Each highlighted matching uses all six labels exactly once. Permuting labels moves between these configurations. The existence theorem for designs imposes additional divisibility and size conditions.',graph(vs,es,m,range(1,7),10)) for i,m in enumerate(matchings)))
    vs=ring(5,240,140,109)+ring(5,240,140,59)
    es=[(off+i,off+(i+1)%5) for off in (0,5) for i in range(5)]+[(i,i+5) for i in range(5)]
    plate('prism-multiflow-bounded-ratios','Which edges leave an interval?','Prism cut criterion, five rungs',
          *(Frame(f'{i} rungs',f'Take the first {i} consecutive rungs on both cycles. Four rail edges cross the two ends, contributing two outer capacities and two inner capacities to the interval inequality.',graph(vs,es,[(off+4,off) for off in (0,5)]+[(off+i-1,off+i) for off in (0,5)])) for i in (1,2,3)))
    pts=[(73+82*i,y) for y in (70,207) for i in range(5)]
    es=[(i,5+j) for i in range(5) for j in range(5) if j in (i,(i+1)%5)]
    plate('rainbow-matchings','Choosing disjoint representatives','Small illustration of indexed matchings',
          Frame('First matching','The five vertical edges form a matching. Edges of one color have disjoint endpoints.',graph(pts,es,[(i,5+i) for i in range(5)])),
          Frame('Second matching','Shift the lower endpoints cyclically to get another five-edge matching on the same vertices.',graph(pts,es,[(i,5+(i+1)%5) for i in range(5)])),
          Frame('Representatives','Take the first vertical edge and the rising or falling edge from the second upper point to the third lower point. The two colors now have disjoint representatives. The paper gives a sufficient size bound for n colors.',graph(pts,es,[(0,5),(1,7)])))
    vs=[(110,90),(285,58),(370,190),(195,222)]
    es=[(0,1),(2,3),(0,2),(1,3)]
    plate('forced-symmetric-global-rigidity','Deleting a whole symmetry orbit','Sharpness construction, two representatives in the plane',
          Frame('Inversion pairs','The two diagonals join opposite points under central inversion. The other two bars are interchanged by the same inversion.',graph(vs,es,es[2:])),
          Frame('One orbit removed','Delete the pair of interchanged bars. Each remaining bar fixes the length of one opposite pair, while their relative angle can vary. This illustrates the construction below the d + 1 threshold.',graph(vs,es[2:],es[2:])))


shortest_paths()
decagons()
cylinders()
systems()
outerplanar()
other_graphs()
