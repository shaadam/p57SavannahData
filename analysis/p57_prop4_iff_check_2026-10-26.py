"""B-579 Prop 4 two-frame endpoint condition: necessary, sufficient, or both?
Claim T: min over feasible joint states K of p_A - p_B equals
  L = y_A/N_A - (y_B+u_B)/N_B  iff  (A-unresolved all 0, B-unresolved all 1) in K;
symmetric for the max endpoint. Exhaustive over every nonempty K of joint label
vectors for u_A,u_B in {0,1,2} (up to 2^16-1 sets), several (y,n). Exact Fractions.
Controls (must fire): C1 'separate feasibility' (some state has s_A=0 and some state
has s_B=u_B) as the condition; C2 off-by-one endpoint L' = L + 1/N_A."""
from fractions import Fraction as Fr
from itertools import product

def run(uA, uB, yA, nA, yB, nB, condition="joint", shift=Fr(0)):
    NA, NB = yA+nA+uA, yB+nB+uB
    states = list(product((0,1), repeat=uA+uB))
    L = Fr(yA,NA) - Fr(yB+uB,NB) + shift
    U = Fr(yA+uA,NA) - Fr(yB,NB)
    bad = 0; tested = 0
    for mask in range(1, 2**len(states)):
        K = [s for i,s in enumerate(states) if mask >> i & 1]
        d = [Fr(yA+sum(s[:uA]),NA) - Fr(yB+sum(s[uA:]),NB) for s in K]
        lo_att, hi_att = (min(d) == L), (max(d) == U)
        if condition == "joint":
            lo_c = tuple([0]*uA+[1]*uB) in K
            hi_c = tuple([1]*uA+[0]*uB) in K
        else:  # separate-frame feasibility only
            lo_c = any(sum(s[:uA])==0 for s in K) and any(sum(s[uA:])==uB for s in K)
            hi_c = any(sum(s[:uA])==uA for s in K) and any(sum(s[uA:])==0 for s in K)
        assert min(d) >= L - shift and max(d) <= U   # outer-bound validity
        tested += 1
        bad += (lo_att != lo_c) + (hi_att != hi_c)
    return tested, bad

cases = [(uA,uB,yA,nA,yB,nB) for uA in range(3) for uB in range(3)
         for (yA,nA,yB,nB) in [(0,0,0,1),(2,6,1,3),(1,1,0,0),(3,2,2,5)]
         if uA+yA+nA>0 and uB+yB+nB>0]
T = B = 0
for c in cases:
    t,b = run(*c); T += t; B += b
print(f"TARGET joint-feasibility iff: {T} feasible sets tested, {B} violations ->",
      "PASS" if B == 0 else "FAIL")
c1 = sum(run(*c, condition="separate")[1] for c in cases)
print(f"CONTROL C1 separate-feasibility condition: {c1} violations ->",
      "FIRED" if c1 > 0 else "DID NOT FIRE (non-discriminating)")
c2 = sum(run(*c, shift=Fr(1, c[2]+c[3]+c[0]))[1] for c in cases)
print(f"CONTROL C2 endpoint shifted by 1/N_A: {c2} violations ->",
      "FIRED" if c2 > 0 else "DID NOT FIRE (non-discriminating)")
# the specific witness: u_A=u_B=1, K={(0,0),(1,1)}: each frame reaches its extremes, difference never does
NA=NB=3; K=[(0,0),(1,1)]
d=[Fr(1+a,NA)-Fr(1+b,NB) for a,b in K]
print("WITNESS y=1,n=1,u=1 per frame, K={(0,0),(1,1)}: differences", [str(x) for x in d],
      "outer bounds", str(Fr(1,3)-Fr(2,3)), str(Fr(2,3)-Fr(1,3)))
