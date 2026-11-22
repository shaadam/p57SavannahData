# Brute-force check of the Proposition 2 family: n=2k+1, central-column barrier.
from collections import deque
def largest(n, cells):
    seen=set(); best=0
    for s in cells:
        if s in seen: continue
        q=deque([s]); seen.add(s); c=0
        while q:
            r,cc=q.popleft(); c+=1
            for p in ((r+1,cc),(r-1,cc),(r,cc+1),(r,cc-1)):
                if p in cells and p not in seen: seen.add(p); q.append(p)
        best=max(best,c)
    return best
ok=True
for k in (1,2,3,5,10):
    n=2*k+1
    before={(r,c) for r in range(n) for c in range(n) if c!=k}
    after=before|{(k,k)}
    b,a=largest(n,before),largest(n,after)
    claim=(b==k*n and a==2*k*n+1 and a-b==k*n+1)
    wrong=(a-b==k*n)  # negative control: an off-by-one formula must fail
    print(n,b,a,a-b,'claim',claim,'control fires',not wrong)
    ok&=claim and not wrong
print('ALL PASS' if ok else 'FAIL')
