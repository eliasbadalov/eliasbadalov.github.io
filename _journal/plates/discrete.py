"""Exact finite examples and coefficient calculations for the catalogue."""
from collections import Counter
from itertools import combinations, permutations, product
from math import comb, gcd, sqrt
from .drawing import experiments, Frame, plate, bars, graph, line, dot, box, text, path, matrix, ring


def coefficients():
    a=[1]+[0]*760
    for n in (14,34,59,79):
        for j in range(n,761):a[j]+=a[j-n]
    for n in (235,236,237,238):
        for j in range(760,n-1,-1):a[j]-=a[j-n]
    assert a==a[::-1] and a[235]==a[525]==-1
    plate('stanton-positivity','The coefficient that drops below zero','Theorem 1, degree-760 polynomial at t = 0',
          *(Frame(f'q^{j}',f'The coefficient of q^{j} is −1. The plot shows the exact coefficients in the thirteen-degree window centered there, computed from the four numerator and four denominator factors. The two windows are mirror images.',bars([(k,a[k]) for k in range(j-6,j+7)],j,unit='coefficient')) for j in (235,525)))
    limit=30
    partitions=[1]+[0]*limit
    for i in range(1,limit+1):
        for n in range(i,limit+1):partitions[n]+=partitions[n-i]
    phi={}
    for k in range(-10,11):
        n=(3*k*k+k)//2
        if n<=limit:phi[n]=(-1 if (k*(k+1)//2)%2 else 1)*(1 if k>=0 else -1)
    coeff=[int(n==0)-sum(v*partitions[n-j] for j,v in phi.items() if j<=n) for n in range(limit+1)]
    assert coeff[:7]==[0]*7 and min(coeff[7:])>0
    plate('false-theta-positivity','The first positive coefficient','Definition of H(q), exact series expansion',
          *(Frame(f'{start}–{start+10}',f'Degrees {start} through {start+10} have coefficients '+', '.join(str(n) for n in coeff[start:start+11])+'. The first seven vanish. The theorem proves positivity in every subsequent degree.',bars([(j,coeff[j]) for j in range(start,start+11)],7 if start==0 else None,unit='coefficient of H(q)')) for start in (0,10,20)))
    # The polar inequalities anchor one potential at zero. Diameter is at most two.
    def polar(parts):
        groups=[j for j,n in enumerate(parts) for _ in range(n)]
        es=[(i,j) for i,j in combinations(range(len(groups)),2) if groups[i]!=groups[j]]
        d=len(groups)-1
        def count(m):
            return sum(all(abs(p[i]-p[j])<=m for i,j in es) for q in product(range(-2*m,2*m+1),repeat=d) for p in [(0,*q)])
        counts=[count(i) for i in range(d+1)]
        numerator=[sum((-1)**j*comb(d+1,j)*counts[k-j] for j in range(k+1)) for k in range(d+1)]
        assert numerator==numerator[::-1]
        return numerator
    frames=[]
    for parts,label in [((1,1,1),'K₃'),((1,2),'K₁,₂'),((2,2),'K₂,₂')]:
        c=polar(parts)
        frames.append(Frame(label,f'Counting integer vertex potentials with one fixed at zero gives numerator coefficients {", ".join(map(str,c))} for {label}. Each edge constrains its potential difference. The theorem gives a formula across all complete multipartite graphs.',bars(list(enumerate(c)),unit='numerator coefficient',maxima=6)))
    plate('complete-multipartite-polar-ehrhart','Reading a polar Ehrhart numerator','Potential inequalities and the complete multipartite formula',*frames)


def ordered_objects():
    pts=lambda word:[(66+i*350/max(1,len(word)-1),213-(v-1)*35) for i,v in enumerate(word)]
    def perm(word,edges=()):
        vs=pts(word)
        return graph(vs,list(zip(range(len(word)-1),range(1,len(word)))),edges,word,11)
    w=(2,3,1,4)
    plate('almost-avoiding-permutations','One deletion from a pattern avoider','Almost-avoidance definition, pattern 231',
          Frame('Occurrence','Read 2, 3, 1 in the first three positions. Their relative order is 231.',perm(w,[(0,1),(1,2)])),
          Frame('Delete the third entry','The remaining subsequence 2, 3, 4 is increasing. It standardizes to 123 and avoids 231, so this example needs exactly one deletion.',perm((2,3,4))))
    frames=[]
    avoid=[w for w in permutations(range(1,7)) if not any(w[a]<w[b]<w[c] for a,b,c in combinations(range(6),3))]
    assert len(avoid)==132
    for m in (1,2,4):
        words=[w for w in avoid if max(abs(x-y) for x,y in zip(w,w[1:]))<=m]
        word=next((w for w in words if max(abs(x-y) for x,y in zip(w,w[1:]))==m),words[0])
        mark=[(j,j+1) for j in range(5) if abs(word[j]-word[j+1])==m]
        frames.append(Frame(f'Cap {m}',f'{len(words)} of the 132 length-six 123-avoiders have every adjacent jump at most {m}. The highlighted segments attain the cap in the displayed permutation. Counts here come from direct enumeration at n = 6.',perm(word,mark)))
    plate('bounded-jump-catalan-permutations','Putting a cap on adjacent jumps','Exact length-six example of the counting function',*frames)
    plate('pop-stack','What a single pop-stack pass reverses','Run example 00 | 21 | 22 | 43',
          Frame('Before','The maximal weakly decreasing runs are 00, 21, 22 and 43. The two highlighted pairs contain the descents.',matrix([[0,0,2,1,2,2,4,3]],[(0,i) for i in (2,3,6,7)],cell=45)),
          Frame('After','Reverse each run. The output 00122234 is weakly increasing, so this inversion sequence is sortable in a single pass.',matrix([[0,0,1,2,2,2,3,4]],[(0,i) for i in (2,3,6,7)],cell=45)))
    frames=[]
    for a in (0,1,2):
        vals=[((1+a)*x)%15 for x in range(15)]
        art=''.join(line((92,232-13*j),(374,232-13*j),'guide') for j in (0,7,14))
        art+=''.join(dot((92+20*i,232-13*v),'hot',5) for i,v in enumerate(vals))
        art+=text(240,262,'input residue x','tick')+text(72,28,'f(x) + ax mod 15','tick','start')
        frames.append(Frame(f'a = {a}',f'For the identity permutation modulo 15, slope {a} gives {len(set(vals))} distinct output residues. A slope is good exactly when every output occurs once. Eight of the fifteen slopes are good for this permutation.',art))
    plate('extremal-permutations-ternary-depth','Testing a slope modulo fifteen','Good-slope definition, first cofactor-five order',*frames)
    frames=[]
    for shift in (0,4,8):
        available={j for j in range(shift+1,shift+16) if gcd(j,15)==1}
        progressions=[]
        for x in sorted(available):
            for step in range(1,15):
                seq=[x]
                while seq[-1]+step in available:seq.append(seq[-1]+step)
                progressions.append(seq)
        seq=max(progressions,key=len)
        rows=[[shift+1+i*5+j for j in range(5)] for i in range(3)]
        art=matrix(rows,[(i,j) for i,row in enumerate(rows) for j,v in enumerate(row) if v in seq],cell=49)
        frames.append(Frame(f'm = {shift}',f'In ({shift}, {shift+15}], the highlighted progression is '+', '.join(map(str,seq))+f'. Its {len(seq)} terms are all coprime to 15. Checking all positive steps in this window gives the same maximum as the paper’s formula.',art))
    plate('shifted-residue-progressions','Sliding a fifteen-integer window','Squarefree formula illustrated at n = 15',*frames)
    experiments['aharoni-howard-degree-prefixes']={'type':'injection','rows':[[1,0,0,0,0],[5,2,2,2,2],[5,3,3,3,3]]}
    plate('aharoni-howard-degree-prefixes','Why three different columns still fail','Three-row witness at n = 5',
          *(Frame(label,desc,matrix([[1,0,0,0,0],[5,2,2,2,2],[5,3,3,3,3]],selected,cell=51)) for label,selected,desc in [
              ('Row sums',[],'The rows sum to 1, 13 and 17. The total is 31, above 6n = 30, and the two smallest row sums total 14, above 2n = 10.'),
              ('Forced column',[(0,0)],'A positive selection must take the 1 in column one of the first row. Neither of the two 5s below it can then be chosen.'),
              ('One injection',[(0,0),(1,1),(2,3)],'Choose distinct columns for the other rows. Every such positive selection gives 1, 2 and 3. Their sum is six, one short of the required seven.'),
              ('Choose columns',[(0,0),(1,1),(2,2)],'Pick one column in each row. Choosing an occupied column exchanges the two rows’ choices. The three smallest-prefix sums must reach 1, 3 and 7 respectively.')]))
    rows=[[j for j in range(4*i,4*i+4)] for i in range(4)]
    ones={1,2,4,6,8,11,14}
    plate('half-duplex-boolean-separation','The transcript at the five-round protocol’s leaf','Definition of F*, final four transmitted bits',
          Frame('Output one','Encode the last four bits abcd as 8a + 4b + 2c + d. The seven highlighted words are exactly the terminal words that output one.',matrix([[f'{v:04b}' for v in r] for r in rows],[(i,j) for i,r in enumerate(rows) for j,v in enumerate(r) if v in ones],cell=52)),
          Frame('Two listeners','When both parties listen in the first round, the reachable words have indices 0, 5, 10, 12, 13 or 15. All six output zero, even though the two listeners may receive different adversarial bits.',matrix([[f'{v:04b}' for v in r] for r in rows],[(i,j) for i,r in enumerate(rows) for j,v in enumerate(r) if v in {0,5,10,12,13,15}],cell=52)))
    for slug,ks in [('skew-schur-ehrhart-three-row',(3,)),('skew-schur-ehrhart-all-rows',(4,))]:
        k=ks[0]
        # Stretched (2,1)/(1) consists of two independent rows of length m.
        d=2*(k-1); L=lambda m:comb(m+k-1,k-1)**2
        coeff=[sum((-1)**j*comb(d+1,j)*L(n-j) for j in range(n+1)) for n in range(d+1)]
        assert coeff==[comb(k-1,j)**2 for j in range(k)]+[0]*(k-1)
        poly='1 + 4t + t²' if k==3 else '1 + 9t + 9t² + t³'
        frames=[]
        for m in (1,2):
            art=''.join(box(240+i*39,90,37,37,'tile')+box(240+(i-m)*39,129,37,37,'tile') for i in range(m))
            frames.append(Frame(f'Stretch {m}',f'The skew shape (2,1)/(1) stretches to two disjoint rows of length {m}. Each weakly increasing row uses letters from 1 to {k}. There are {L(m)} tableaux at this stretch.',art))
        frames.append(Frame('Numerator',f'The stretched count is the square of a binomial coefficient. Its ordinary Ehrhart numerator over {k} letters is {poly}. All its zeros are real and negative.',bars(list(enumerate(coeff[:k])),unit='coefficient')))
        plate(slug,f'Two independent rows over {k} letters','Stretched skew-tableau counting function',*frames)
    def desc(order):
        return Counter(sum(a>b for a,b in zip(w,w[1:])) for w in permutations((1,2,3)) if all(w.index(a)<w.index(b) for a,b in order))
    assert desc([(1,3)])=={0:1,1:2} and desc([])=={0:1,1:4,2:1}
    plate('width-three-unit-interval-orders','Deleting one comparability','Width-three compatibility theorem, three labeled unit intervals',
          *(Frame(label,caption,''.join(line((87+140*x,68+i*66),(227+140*x,68+i*66),'curve')+dot((87+140*x,68+i*66),'point',4)+dot((227+140*x,68+i*66),'point',4)+text(64,73+i*66,i+1) for i,x in enumerate((0,.5,last)))) for label,last,caption in [
              ('One relation',1.3,'Interval 1 ends before interval 3 begins. The only comparability is 1 < 3. Counting descents of linear extensions gives 1 + 2t.'),
              ('Move interval 3',.9,'All three intervals now intersect. Removing 1 < 3 gives descent polynomial 1 + 4t + t². With this common endpoint labeling, the theorem covers every convex combination of the two polynomials.')]))


def finite():
    frames=[]
    for n in (3,4,5):
        vals={1}
        for j in range(1,n+1): vals|={j*x for x in vals}
        fact=1
        for j in range(1,n+1):fact*=j
        div=[j for j in range(1,fact+1) if fact%j==0]
        rows=[div[i:i+4] for i in range(0,len(div),4)]
        while len(rows[-1])<4:rows[-1].append('')
        art=matrix(rows,[(i,j) for i,row in enumerate(rows) for j,v in enumerate(row) if v in vals],cell=48)
        frames.append(Frame(f'k = {n}',f'For the set {{1,…,{n}}}, {len(vals)} distinct subset products occur among the {len(div)} divisors of {n}! = {fact}. Highlighted entries are attained. This comparison at n = k is one slice of the uniform estimate.',art))
    plate('factorial-divisor-subset-products','Which divisors occur as subset products?','The factorial-divisor comparison at n = k',*frames)
    vals=list(range(16))
    sets=[(2,0),(4,1),(4,3)]
    plate('barat-varju-divisibility','A disjoint cover in one period','Finite example of the divisibility theorem',
          *(Frame(label,f'The marked positions are {r} modulo {m}. The three classes 0 mod 2, 1 mod 4 and 3 mod 4 cover every integer exactly once. The first modulus divides four, and each modulus-four class has the other as a witness.',matrix([vals[i:i+4] for i in range(0,16,4)],[(v//4,v%4) for v in vals if v%m==r],cell=47)) for (m,r),label in zip(sets,['Even','1 mod 4','3 mod 4'])))
    pts=ring(7);seed={0,1,3}
    frames=[]
    for j in (1,2,4):
        moved={(x+j)%7 for x in seed}; common=seed&moved
        assert len(common)==1
        art=path([pts[i] for i in sorted(seed)],'area',True)+path([pts[i] for i in sorted(moved)],'accent',True)+graph(pts,[],[],range(7),11)
        for x in common:art+=dot(pts[x],'hot',11)+text(*pts[x],x,'node-text')
        frames.append(Frame(f'Shift {j}',f'The blocks {{0, 1, 3}} and its translate by {j} meet only at {next(iter(common))}. Every nonidentity translate meets it once, which is below t = 2. This orbit illustrates a separated block.',art))
    plate('invariant-packings','How far a block overlaps its translates','Separated-block criterion, cyclic example on seven labels',*frames)
    frames=[]
    for m in (3,6,12):
        weights=[comb(m,i)**3 for i in range(m+1)]; total=sum(weights);peak=max(weights)/total
        frames.append(Frame(f'm = {m}',f'In the balanced bipartite construction, the component indexed by p has size proportional to the cube of the binomial coefficient C(m,p). The largest component here contains {100*peak:.2f}% of the perfect matchings.',bars([(i,w/total) for i,w in enumerate(weights)],m//2,unit='fraction of all matchings',maxima=.6)))
    plate('giant-switch-components','The mass of a switch component','Bipartite six-cycle blow-up, exact component enumerator',*frames)
    def parts(count,size):
        art=''
        for i in range(count):
            x=240+(i-(count-1)/2)*82
            for j in range(size):
                art+=dot((x,140+(j-(size-1)/2)*31),'hot' if i==0 else 'point',8)
        return art
    plate('zhu-orbit-harmonics','Two partitions of the same fifteen labels','Graded-containment counterexample, rectangular block sizes',
          Frame('Five triples','One point stands for one label and each column represents a block. Shape (3⁵) has five blocks of size three. The associated pair indicators record which pairs share a block.',parts(5,3)),
          Frame('Three quintuples','Shape (5³) has three blocks of size five. The degree-four witness in the paper distinguishes the graded ideals of the two full partition loci.',parts(3,5)))
    frames=[]
    for h in ([1]*8,[3,2,2,1,1,1,1,1],[6,1,1,1,1,1,1,1]):
        n=sum(h); cell=205/n; x=135;y=36; art=box(x,y,205,205,'outline')
        for s in h:
            art+=box(x,y,s*cell,s*cell,'wash')
            x+=s*cell;y+=s*cell
            art+=line((135,y),(340,y),'guide')+line((x,36),(x,241),'guide')
        frames.append(Frame('Order '+str(n),'The eight required subsquare orders are '+', '.join(map(str,h))+f'. Each shaded square uses its own rows and columns. The theorem supplies a Latin square with disjoint symbol sets as well. The diagram specifies the prescribed positions.',art))
    plate('latin-subsquares','Eight disjoint subsquares on the diagonal','Eight-part realization theorem',*frames)
    vals=[(p,k) for k in range(1,6) for p in range(1,6) if p==1 or k==1 or (p,k) in [(2,2),(2,3),(3,2)]]
    rows=[['✓' if (p,k) in vals else '·' for p in range(1,6)] for k in range(1,6)]
    plate('zonoid-mixed-volume-cones','The polyhedral cases in the parameter grid','Classification of Cₖₚ,ₚ',
          *(Frame(f'k = {k}',f'Columns give p = 1 through 5 and rows give k = 1 through 5 from the top. A check marks a polyhedral cone. At k = {k}, the highlighted cases in this window have p = '+', '.join(str(p) for p in range(1,6) if (p,k) in vals)+'.',matrix(rows,[(k-1,p-1) for p in range(1,6) if (p,k) in vals],cell=42)) for k in (1,2,3,4)))


def six_design():
    slug = 'block-transitive-six-designs-index-two'
    points = set(range(1, 9))
    blocks = [points - {j} for j in sorted(points)]
    six_sets = list(combinations(sorted(points), 6))
    assert all(sum(set(s) <= block for block in blocks) == 2 for s in six_sets)

    def incidence(selected):
        art = text(64, 32, 'Block', 'tick') + text(306, 18, 'Point', 'tick')
        for j in sorted(points):
            art += text(147 + j * 31, 42, j, 'tick')
        for j, block in enumerate(blocks, 1):
            y = 48 + j * 25
            active = selected and set(selected) <= block
            art += f'<g data-omits="{j}">'
            art += text(70, y + 4, f'omit {j}', 'tick')
            for k in sorted(points):
                x = 147 + k * 31
                if k != j:
                    art += dot((x, y), 'hot' if active else 'point', 5)
                else:
                    art += line((x - 4, y), (x + 4, y), 'edge')
            art += '</g>'
        return art

    plate(slug, 'Eight blocks, two ways to extend six points', 'Main theorem · the complete 6-(8, 7, 2) design',
          Frame('The eight blocks', 'Each row is one seven-point block. A dot marks a point in the block and a dash marks its one omission. All eight rows are needed for the complete design.', incidence(None)),
          Frame('Choose six points', 'Any six points leave two out. Omit either of those two to get a seven-point block containing all six. The two highlighted rows are precisely those blocks. The paper proves uniqueness under block-transitivity and 6 < k < v.', incidence(six_sets[0])))
    experiments[slug] = {'type':'six-design', 'subsets':six_sets}


def chow_thresholds():
    # Proposition 2, flag vector and coefficient matrix for the three-coloop truncation.
    def coefficients_at(q):
        m, p = q*q + q + 1, q**4
        lines, h = q**3 * (q**3 + m), q*q * (q*q + 1) * m
        u, v = p*m + comb(m, 2), p*comb(m, 2) + comb(m, 3)
        flags = (1, p+m, lines+u, q*lines+2*u, h+v, (q*q+1)*h+3*v,
                 (2*q*q+q)*h+3*v, (q*(q*q+q)+2*q*q)*h+6*v)
        rows = ((12,8,8,0,7,0,0,0), (23,41,48,19,29,19,12,0), (24,58,80,46,36,46,24,6))
        return tuple(sum(w*f for w,f in zip(row,flags)) for row in rows)

    def discriminant(q):
        a,b,c = coefficients_at(q)
        B,C = b-3,c-2*a
        return a*a*B*B - 4*B**3 - 4*a**3*C - 27*C*C + 18*a*B*C

    def minor(q):
        a,b,c = coefficients_at(q)
        return b*b-a*c

    assert coefficients_at(89) == (14103339808227050,418296117949064749,3143252310605460280)
    assert coefficients_at(479) == (9740439054221437556050,289354893920080265877149,8685259805896194766832320)
    assert discriminant(88) > 0 > discriminant(89) and minor(473) > 0 > minor(474)
    root_samples = [(q, discriminant(q)/(100*q**33)) for q in (73,79,81,83,89,97,101)]
    minor_samples = [(q, minor(q)/q**17) for q in (449,457,461,463,467,479,487,491)]
    plate('left-augmented-chow-rank-threshold', 'Two thresholds in one rank-six family', 'Proposition 2 · three-coloop truncation, prime-power parameters',
          Frame('Nonreal roots', 'The cubic discriminant turns negative at q = 89. A negative value forces nonreal roots in the left augmented Chow polynomial. Bars show selected prime powers, divided by 100q³³ to make the change of sign visible.', bars(root_samples,89,unit='Δ / (100q³³)')),
          Frame('Log-concavity', 'The coefficient minor b² − ac is already negative at the integer 474. The next admissible prime power is 479. Bars show selected prime powers and the minor divided by q¹⁷; its sign is unchanged.', bars(minor_samples,479,unit='(b² − ac) / q¹⁷')))


six_design()
chow_thresholds()
coefficients()
ordered_objects()
finite()
