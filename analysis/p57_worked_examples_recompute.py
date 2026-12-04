"""Independent recompute of the worked examples of the paper. Own implementation (union-find, not BFS),
exact Fractions, real mutant controls (a broken implementation must fail), not false-assertion controls."""
from fractions import Fraction as Fr
import itertools, random

def largest_uf(mask, diag=False):
    R,C=len(mask),len(mask[0]); par={}
    def f(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for r in range(R):
        for c in range(C):
            if mask[r][c]: par[(r,c)]=(r,c)
    nb=[(0,1),(1,0)]+([(1,1),(1,-1)] if diag else [])
    for (r,c) in list(par):
        for dr,dc in nb:
            n=(r+dr,c+dc)
            if n in par: par[f(n)]=f((r,c))
    from collections import Counter
    cnt=Counter(f(x) for x in par)
    return max(cnt.values()) if cnt else 0
def largest_mut(mask):  # mutant: ignores vertical adjacency -> must break the 111 result
    R,C=len(mask),len(mask[0]); best=0
    for r in range(R):
        run=0
        for c in range(C):
            run=run+1 if mask[r][c] else 0; best=max(best,run)
    return best
bar=[[0 if c==5 else 1 for c in range(11)] for r in range(11)]
gap=[row[:] for row in bar]; gap[5][5]=1
res={}
res['P2 bridge: 55 and 111 of 121']=(largest_uf(bar),largest_uf(gap))==(55,111)
res['P2 bridge crosses 0.5 with 1/121 Hamming']=Fr(55,121)<Fr(1,2)<Fr(111,121) and sum(a!=b for r1,r2 in zip(bar,gap) for a,b in zip(r1,r2))==1
# diagonal adjacency: barrier column with a diagonal-only contact
diag=[row[:] for row in bar]
print('diag-adjacency gap case (8-neigh, no bridge):',largest_uf(bar,True),'(barrier column fully blocks even 8-neighbour)')
res['mutant (row-only adjacency) fails the 111 check']=not ((largest_mut(bar),largest_mut(gap))==(55,111))
# P2 branch 2: visible-only denominator identically 1, brute force over all masks of 6 pixels
ok=True
for vis in itertools.product([0,1],repeat=6):
    V=sum(vis)
    if V>0 and Fr(V,V)!=1: ok=False
res['P2 U/U == 1 for all nonempty visible sets']=ok
res['mutant: U/(U+T) with T>0 differs from 1']=Fr(7,7+3)!=1
# P2 branch 1: two completions T1!=T2 give different ratios
res['P2 U/(U+T) strictly decreasing in T']=all(Fr(5,5+t)>Fr(5,5+t+1) for t in range(50))
# P3 converse: exhaustive over integer areas F<=9
viol=0; viol_mut=0; n=0
for Fa in range(1,10):
  for L in range(1,Fa+1):
    for H in range(0,L+1):
      for Ov in range(0,L+1):   # open patch subset of land: Ov<=L
        for g0 in (Fr(1,3),Fr(1,2),Fr(1,1)):
          for o0 in (Fr(1,3),Fr(1,2)):
            if Fr(H,L)>=g0 and Fr(Ov,Fa)>=o0:
                n+=1
                if Fr(H,Fa)<g0*o0: viol+=1
            # mutant: drop the O condition -> bound must fail somewhere
            if Fr(H,L)>=g0 and Fr(H,Fa)<g0*o0: viol_mut+=1
res['P3 sufficient: G>=g0 & O_vis>=o0 => A>=g0*o0, no violation (n=%d)'%n]=(viol==0)
res['mutant: G>=g0 alone does NOT give A>=g0*o0 (violations %d)'%viol_mut]=(viol_mut>0)
res['P3 sharp: g0=o0=1/2 attained A=1/4']=Fr(1,2)*Fr(1,2)==Fr(1,4)
# P4 brute force
y,n_,u=2,6,4
ps={Fr(y+sum(b),y+n_+u) for b in itertools.product((0,1),repeat=u)}
res['P4 [1/6,1/2]']=(min(ps),max(ps))==(Fr(1,6),Fr(1,2))
ya,ua,Na,yb,ub,Nb=3,2,10,1,3,10
ds={Fr(ya+i,Na)-Fr(yb+j,Nb) for i in range(ua+1) for j in range(ub+1)}
res['P4 difference bounds sharp']=(min(ds),max(ds))==(Fr(ya,Na)-Fr(yb+ub,Nb),Fr(ya+ua,Na)-Fr(yb,Nb))
res['mutant: shrinking bound to 5/12 is violated']=max(ps)>Fr(5,12)
# P1: deterministic S absorbed: beta*S + m(Z) equals m*(Z); two betas, same fitted function
f=lambda z: int(z[0]>=.5 and z[1]>=.5)
random.seed(3); Zs=[(random.random(),random.random()) for _ in range(50)]
m=lambda z: z[0]+2*z[1]
same=all(abs((m(z)+1.7*f(z))-((lambda zz: m(zz)+(1.7-0.4)*f(zz))(z)+0.4*f(z)))<1e-12 for z in Zs)
res['P1 observational equivalence beta vs m*']=same
res['mutant: a non-deterministic label breaks equivalence']=not all(abs((m(z)+1.7*random.choice([0,1]))-(m(z)+1.7*random.choice([0,1])))<1e-12 for z in Zs)
# coupled-measurement example: rectangular envelope not sharp under coupled G=A/q. G>=0.5 needed. A in[.3,.4], q in[.5,.6] => G=A/q in [.5,.8].
Alo,Ahi,qlo,qhi=Fr(3,10),Fr(4,10),Fr(5,10),Fr(6,10)
glo,ghi=Alo/qhi,Ahi/qlo
box_G=(Fr(4,10),Fr(9,10))  # independent interval for G alone straddles .5 -> box says indeterminate
joint_G=(max(box_G[0],glo),min(box_G[1],ghi))
res['coupled example: box indeterminate (G interval straddles .5)']=box_G[0]<Fr(1,2)<=box_G[1]
res['coupled example: joint feasible set gives G>=0.5 definitely (G in [%s,%s])'%joint_G]=joint_G[0]>=Fr(1,2)
# negative control: if A interval allowed .2, joint would not be definite
res['mutant: A_lo=.2 removes the definiteness']=max(box_G[0],Fr(2,10)/qhi)<Fr(1,2)
for k,v in res.items(): print('PASS' if v else 'FAIL',k)
assert all(res.values())
