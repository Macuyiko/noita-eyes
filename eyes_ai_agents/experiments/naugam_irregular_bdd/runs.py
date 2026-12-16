from model import *
from collections import Counter
def runs(H):
    out=[]
    for p in H:
        if (p-1)%83 in H:continue
        run={p};i=(p+1)%83
        while i in H:run.add(i);i=(i+1)%83
        out.append(run)
    return out
def main():
    d=Counter();lengths=Counter()
    W=[{(p+i)%83 for i in range(41)} for p in range(83)]
    for sig,h in shapes():
        H={p for p in range(83) if h>>p&1}
        R=runs(H)
        vals=[min(len((H-r)-w) for w in W) for r in R]
        d[tuple(sorted(vals))]+=1;lengths[sum(len(r)==1 for r in R)]+=1
    print(d,lengths)
if __name__=='__main__':main()
