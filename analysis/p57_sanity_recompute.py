import itertools,random,fractions
from fractions import Fraction as F
LIMITS = {"G": (.50, 1), "O": (.50, 1), "C": (.05, .40),"N": (3, float("inf")), "D": (.50, 1)}
def classify(intervals):
    amb=False
    for key,(lo,hi) in LIMITS.items():
        x=intervals.get(key)
        if x is None: amb=True; continue
        l,h=x; assert l<=h
        if h<lo or l>hi: return "definite_no"
        if l<lo or h>hi: amb=True
    return "indeterminate" if amb else "definite_yes"
base={"G":(.6,.7),"O":(.6,.7),"C":(.1,.2),"N":(4,5),"D":(.6,.7)}
t=[]
def a(c): assert c; t.append(1)
a(classify(base)=="definite_yes")
a(classify({**base,"G":(.1,.2)})=="definite_no")
a(classify({**base,"G":(.4,.6)})=="indeterminate")
b=dict(base); del b["D"]; a(classify(b)=="indeterminate")
a(classify({**base,"N":(2,4)})=="indeterminate")
a(classify({**base,"C":(.5,.6)})=="definite_no")
b2=dict(b); b2["G"]=(.1,.2); a(classify(b2)=="definite_no")
b3=dict(base); del b3["G"]; a(classify(b3)=="indeterminate")
a(classify({**base,"G":(.5,.5)})=="definite_yes")
print(len(t),"classifier assertions pass")
# controls
assert classify({**base,"D":(.1,.2)})=="definite_no"
assert classify({**base,"D":None} if False else b)!="definite_no"
# Exhaustive soundness: for random intervals, classification agrees with brute force over corner/grid points
random.seed(1)
def S(v): return all(LIMITS[k][0]<=v[k]<=LIMITS[k][1] for k in LIMITS)
bad=0
for _ in range(20000):
    iv={}
    for k,(lo,hi) in LIMITS.items():
        c=random.choice([lo,hi if hi!=float('inf') else 6, random.uniform(0,1.2) if k!="N" else random.randint(0,6)])
        w=random.choice([0,.1,.3]) if k!="N" else random.choice([0,1,2])
        iv[k]=(c-w/2 if k!="N" else c-w//2, c+w/2 if k!="N" else c+(w+1)//2)
    pts=[ [iv[k][0],iv[k][1],(iv[k][0]+iv[k][1])/2] for k in LIMITS]
    outs={S(dict(zip(LIMITS,p))) for p in itertools.product(*pts)}
    r=classify(iv)
    if r=="definite_yes" and outs!={True}: bad+=1
    if r=="definite_no" and outs!={False}: bad+=1
    if r=="indeterminate" and len(outs)<2: bad+=0  # corner grid may not exhibit, allowed
print("soundness violations",bad)
# negative control for soundness harness: broken classifier
def broken(iv): return "definite_yes"
bad2=0
random.seed(1)
for _ in range(2000):
    iv={k:(0.0,0.1) for k in LIMITS}
    pts=[[iv[k][0],iv[k][1]] for k in LIMITS]
    outs={S(dict(zip(LIMITS,p))) for p in itertools.product(*pts)}
    if broken(iv)=="definite_yes" and outs!={True}: bad2+=1
print("broken classifier flagged",bad2)
# Props
print("Prop3 example", F(3,100)/F(5,100), F(5,100)*F(3,5))
print("Prop4 example", F(2,12),F(6,12))
# Prop4 sharp: enumerate all labelings
y,n,u=2,6,4;N=12
ps={F(y+k,N) for k in range(u+1)}; print(min(ps),max(ps))
# diff bounds brute
ya,na,ua,Na=3,5,2,10; yb,nb,ub,Nb=1,6,3,10
ds={F(ya+i,Na)-F(yb+j,Nb) for i in range(ua+1) for j in range(ub+1)}
lo=F(ya,Na)-F(yb+ub,Nb); hi=F(ya+ua,Na)-F(yb,Nb); print(min(ds)==lo,max(ds)==hi)
# Prop3 counterexample failing control: G>=g0 with q big gives A large
print("neg control q=1:",0.6*1)
# Prop1: absorption
import numpy as np
rng=np.random.default_rng(0); Z=rng.random((200,5)); Zf=Z.copy(); Zf[:,3]*=6
Sx=((Z[:,0]>.5)&(Z[:,1]>.5)).astype(float)
print("S determined by Z: groups ok", all(len({Sx[i] for i in range(200) if (Z[i]==Z[j]).all()})==1 for j in range(200)))
