"""Spectral, probability and asymptotic figures with explicit normalizations."""
from collections import Counter
from itertools import combinations, product
from math import ceil, comb, cos, exp, log2, pi, sin, sqrt
from .drawing import Frame, plate, plot, bars, graph, line, dot, box, text, path, matrix, ring


def smooth(slug,title,source,fn,xr,yr,xlabel,ylabel,states):
    frames=[Frame(label,detail,plot(fn,xr,yr,x,xlabel=xlabel,ylabel=ylabel)) for x,label,detail in states]
    plate(slug,title,source,*frames)


def quantitative():
    decay=lambda r:exp(-r*r/4)
    smooth('same-time-heat-comparison','How the displacement bound decays','Same-time heat-kernel inequality',
           decay,(0,5),(0,1),'|z| / √t','Gaussian multiplier',
           [(x,f'r = {x}',f'At displacement |z| = {x}√t the trace multiplier is {decay(x):.4f}. The curve is the bound on the displacement integral divided by the trace whenever the latter is positive and finite.') for x in (0,2,4)])
    cross=lambda u:exp(-pi/(16*sqrt(6*u))) if u else 0
    smooth('growing-width-rectangle-partitions','The crossover in the rectangle count','Main theorem, limiting multiplicative ratio',cross,(0,1),(0,1),'λ','limiting ratio',
           [(x,f'λ = {x:g}',f'When n/(m⁷Hₘ) tends to {x:g}, the normalized count tends to {cross(x):.4f}. The curve is the asymptotic ratio exp(−π/(16√(6λ))).') for x in (.01,.1,1)])
    event=lambda m:m*m*exp(-m)/2
    smooth('sharp-poisson-edge-statistics','Why the matching peaks at two','Rank-two lower example, Poisson mass at target two',event,(0,7),(0,.3),'mean λ','probability of two',
           [(x,f'λ = {x:g}',f'For a Poisson variable of mean {x:g}, the mass at two is {event(x):.4f}. The limiting count in the matching example has this law. Its maximum is 2/e² at λ = 2.') for x in (1,2,4)])
    vals=lambda r,n:max(0,7-r if n-r==6 else (n-r)**2//8+2-r)
    plate('fixed-chromatic-alon-tarsi-extremum','The exceptional sixth excess vertex','Formula for Fᵣ(n), horizontal axis T = n − r',
          *(Frame(f'r = {r}',f'At chromatic number {r}, the highlighted bar has n − r = 6. Its value is {vals(r,r+6)}. The theorem replaces the usual floor formula by max(0, 7 − r) in this column.',bars([(i,vals(r,i+r)) for i in range(4,13)],6,unit='largest least join size',maxima=16)) for r in (4,5,6)))
    rs=lambda n:(2+sqrt(2*(n+2)/(n+1)))/n
    plate('variance-resistance-binomial-gamma-counts','How the binomial threshold falls','Binomial theorem for n ≥ 5',
          *(Frame(f'n = {n}',f'For {n} trials the critical odds ratio is {rs(n):.4f}. Resistance holds when min(p, 1 − p)/max(p, 1 − p) is at most this threshold. The paper treats the four-trial boundary separately.',bars([(j,rs(j)) for j in range(5,16)],n,unit='critical odds ratio',maxima=1)) for n in (5,8,15)))
    plate('lorentz-cut-exponents','The exponent as independent cuts are added','Sharp cut threshold, horizontal axis is the number of cuts',
          *(Frame(f'd = {d}',f'For dimension {d}, the plot gives the least exponent that works for every arrangement at each admissible number of independent spatial cuts, m = 1 through {d-1}.',bars([(m,min((d-2)/2,max((d-3)/2,(d-1)/(m+2)))) for m in range(1,d)],unit='least exponent β',maxima=3)) for d in (4,5,8)))
    plate('extension-complexity-cartesian-powers','What each extra copy costs','Liu’s polytope, exact formula ⌈79d/2⌉',
          *(Frame(f'd = {d}',f'The {d}-fold Cartesian power has extension complexity {ceil(79*d/2)}. Counting 40 inequalities per factor would give {40*d}. The vertical scale shows the saving in inequalities.',bars([(i,40*i-ceil(79*i/2)) for i in range(1,9)],d,unit='inequalities saved',maxima=4)) for d in (2,5,8)))
    plate('manin-matrix-variety','Dimensions of the two components through zero','Component dimension theorem',
          *(Frame(f'n = {n}',f'For matrices of size {n}, the two stated components through the origin have dimensions {2*n*n+3} and {n*n+3*n}. The lengths represent dimensions, without projecting either component into the plane.',bars([('2n² + 3',2*n*n+3),('n² + 3n',n*n+3*n)],unit='dimension',maxima=55)) for n in (2,3,5)))
    pts=[5,7,9,11,13,15]
    def ortho(m):
        s=(m+1)//2
        return 1+max(comb(s,2)+ceil(s/2),4*s-7)
    plate('odd-orthogonal-erdos-szekeres','The exact thresholds for odd targets','Main theorem, odd target sizes 5 through 15',
          *(Frame(f'{m} points',f'The exact orthogonal Erdős–Szekeres number at target {m} is {ortho(m)}. The bars evaluate the maximum of the two expressions in the theorem, plus one.',bars([(j,ortho(j)) for j in pts],m,unit='threshold order')) for m in (5,7,13)))
    plate('convex-partition-dimension','Where the three-dimensional bounds separate','Dimension comparison for n ≥ 6',
          *(Frame(f'n = {n}',f'For {n} parts, the construction gives dimension at least {5*n-10}. The proposed value was {4*n-5}. The plotted difference is a guaranteed excess, not an exact dimension of the whole partition space.',bars([(k,k-5) for k in range(6,15)],n,unit='excess over 4n − 5')) for n in (6,10,14)))
    plate('fixed-marginal-gini-deficit','The leading deficit with uniform marginals','Ordinary Euclidean distance, leading normalized deficit',
          *(Frame(f'd = {n}',f'For the normalized gap below the spherical bound at d = {n}, the leading term 9/(160d³) is {9/(160*n**3):.6g}. Doubling d divides this term by eight. The bars show the leading term alone, without finite-dimensional remainder estimates.',bars([(k,1e6*9/(160*k**3)) for k in (10,20,40)],n,unit='leading term × 10⁶')) for n in (10,20,40)))


def laws():
    samples=[(0,.2),(1,.5),(3,.3)]
    def sticks(atoms):
        xy=lambda x,m:(92+47*x,219-290*m)
        art=line((49,219),(446,219),'guide')
        for x in range(8):art+=text(xy(x,0)[0],245,x,'tick')
        for x,m in atoms:
            a=xy(x,m);art+=line(xy(x,0),a,'curve')+dot(a,'hot',6)+text(a[0],a[1]-12,f'{m:.1f}')
        return art
    plate('gaussian-mmse-finite-laws','Three laws with the same MMSE curve','Finite-support identification, exact symmetries',
          Frame('Original','Masses 0.2, 0.5 and 0.3 sit at 0, 1 and 3. Horizontal positions are support values. Stem heights are their probabilities.',sticks(samples)),
          Frame('Translate','Move each support point three units to the right. Subtracting the known observation shift restores the original Gaussian estimation problem at every signal-to-noise ratio.',sticks([(x+3,m) for x,m in samples])),
          Frame('Reflect','The map x ↦ 5 − x reverses the order of the support while carrying the masses along. Reflection preserves squared estimation error. The paper proves the converse for finite real laws.',sticks([(5-x,m) for x,m in samples])))
    plate('finite-gaussian-mmse-identification','Uniform laws on arithmetic progressions','Uniform arithmetic progression against a bounded competitor',
          *(Frame(f'{n} atoms',f'A uniform law on these {n} equally spaced points gives each mass 1/{n}. For this class the paper identifies the input, up to translation and reflection, against an arbitrary bounded real competitor from high-SNR tail equality.',sticks([(j*gap,1/n) for j in range(n)])) for n,gap in ((2,3),(3,2),(4,2))))
    frames=[]
    for n in (2,4,6):
        dist=[comb(n,i)/2**n for i in range(n+1)]
        frames.append(Frame(f'{n} coins',f'The sum of {n} independent uniforms on {{0, 1}} has masses '+', '.join(str(comb(n,i)) for i in range(n+1))+f' divided by {2**n}. The two-coin law gives the sharp-order equality case for two equal gaps.',bars(list(enumerate(dist)),unit='probability',maxima=.5)))
    plate('six-summand-renyi-entropy','Adding equal-gap pairs','Equality example and repeated convolution',*frames)
    frames=[]
    for word in ('0101010','0101011','0000000'):
        counts=Counter(''.join(word[i] for i in kept) for kept in combinations(range(7),4))
        freq=Counter(counts.values()); H=-sum(n/35*log2(n/35) for n in counts.values())
        frames.append(Frame(word,f'The 35 ways to keep four positions yield {len(counts)} possible input words. The horizontal axis is embedding multiplicity, the vertical axis counts distinct inputs of that multiplicity. The posterior entropy is {H:.4f} bits.',bars(sorted(freq.items()),unit='number of input words')))
    plate('three-insertion-posterior-entropy','Which inputs could have produced seven bits?','Exact embedding counts, n = 7',*frames)
    def product_mass(p):return [(1-p[0])*(1-p[1]),(1-p[0])*p[1],p[0]*(1-p[1]),p[0]*p[1]]
    p,q=(.4,.8),(.1,.3)
    frames=[]
    for title,a,b in [('Original pair',p,q),('Equalize means',(.6,.6),(.2,.2))]:
        diffs=[x-y for x,y in zip(product_mass(a),product_mass(b))]
        tv=sum(map(abs,diffs))/2
        frames.append(Frame(title,f'The two Bernoulli parameter pairs are {a} and {b}. Each bar is the first product probability minus the second. Half the sum of their absolute values gives total variation {tv:.3f}.',bars(list(zip(['00','01','10','11'],diffs)),unit='signed mass difference')))
    plate('two-bernoulli-homogenization','A pair of product laws before and after averaging','Two-coordinate total variation, worked example',*frames)
    plate('random-additive-stabilizer-list-decoding','How many of three local symbols miss?','Exact list-of-two analysis, local image costs at Q = 4',
          *(Frame(label,f'For anchored triples (0,u,v) over a four-symbol alphabet, {count} of the 16 ordered choices have best local miss count {i}. Choose the most frequent symbol as the local center.',bars([(0,1),(1,9),(2,6)],i,unit='ordered pairs (u, v)',maxima=9)) for i,label,count in [(0,'All equal',1),(1,'Two equal',9),(2,'All distinct',6)]))
    # A concrete pair (g1²−g2², 2g1g2) maps radius r to radius r².
    frames=[]
    for r in (.6,.9,1.2):
        R=67*r*r
        art=dot((240,140),'outline',R)+line((82,140),(399,140),'guide')+line((240,27),(240,250),'guide')
        for i in range(8):
            angle=2*pi*i/8
            art+=dot((240+R*cos(angle),140-R*sin(angle)),'hot',4)
        frames.append(Frame(f'r = {r:g}',f'For the centered quadratic pair (g₁² − g₂², 2g₁g₂), inputs on a circle of radius {r:g} map onto a circle of radius {r*r:.2g} with doubled angle. This is the image of a fixed-radius slice, not a Gaussian sample or a Lévy density.',art))
    plate('signed-gaussian-quadratic-forms','A pair of quadratic forms on a circle','Worked finite-dimensional example of the main theorem',*frames)
    base=line((65,213),(415,213),'guide')+text(65,243,'−π','tick')+text(240,243,'0','tick')+text(415,243,'π','tick')
    plate('gaussian-ball-spectral-monotonicity','Adding lines or a band of frequencies','Ball-exponent equality criterion, integer-time examples',
          Frame('Two atoms','A symmetric pair of spectral atoms is singular. Adding an independent process with this spectral measure leaves the positive-level two-sided ball exponent unchanged.',base+''.join(line((x,213),(x,78),'accent')+dot((x,78),'hot',6) for x in (159,321))),
          Frame('A band','Constant positive density on an interval is absolutely continuous. Adding an independent process with this symmetric band produces a strict exponent gap under the theorem’s hypotheses. The height represents density here.',base+box(160,98,160,115,'wash')+path([(160,213),(160,98),(320,98),(320,213)],'curve')))
    plate('zhang-exact-information-attainment','Attainment on an equal-entropy slice','Finite-alphabet attainment with both marginal entropies normalized to one',
          *(Frame(label,detail,line((70,145),(410,145),'edge')+line((73,145),(236,145),'accent')+dot((70,145),'hot',6)+dot((240,145),'ring',6)+dot((410,145),'point',5)+dot((70+340*z,145),'marker',10)+''.join(text(x,180,y) for x,y in [(70,'0'),(240,'½'),(410,'1')])+text(240,220,'mutual information z','tick')) for z,label,detail in [
              (.25,'Interior','With H(X) = H(Y) = 1 and z = ¼, the strict inequality 2z < 1 holds. The profile admits M = z.'),
              (.5,'Threshold','At z = ½ the strict inequality fails. The midpoint is excluded from the positive-information attainment region.'),
              (1,'Deterministic','At z = 1 the competing minimum is attained on the deterministic boundary. Here that minimum is zero, whereas z is one.')]))
    plate('noisy-high-deletion-limits','Where the source boundaries disappear','Channel definition, one possible Poisson-repeat realization',
          Frame('Repeat counts','For input 0, 1, 0, suppose the independent repeat counts are 2, 0, 1. Two copies of the first zero survive, the middle symbol disappears and one copy of the last zero survives.',matrix([['0','1','0'],['2','0','1']],[(1,j) for j in range(3)],cell=63)),
          Frame('Fresh noise','The three emitted zeros pass independently through the fixed noise channel. The rows show one possible input/output pair for a binary symmetric channel. The receiver sees only the concatenation 010.',matrix([['0','0','0'],['0','1','0']],[(1,1)],cell=63)))


quantitative()
laws()
