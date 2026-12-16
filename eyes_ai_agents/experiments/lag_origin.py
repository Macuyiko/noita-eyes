from branch_phase import *
from collections import defaultdict
import random
f=Path(__file__)
def conflicts(rows,s,starts,spans):
    # common entry immediately before raw starts, free shared previous input
    sets={};which=defaultdict(list)
    for k,i,j in spans:
        Z=[set()for _ in range(83)]
        for t in range(starts,j):
            for h in range(37):
                x=(h-(t-starts)*s)%83
                if rows[k][t]in Z[x]:Z[x]=set(range(83))
                Z[x].add(rows[k][t])
                if t>=i:
                    sets[k,t,h]=Z[x].copy()
                    which[x].append((k,t,h))
    return [(v,w)for q in which.values()for v,w in itertools.combinations(q,2)if v[0]!=w[0] and not sets[v]&sets[w]]
def pairs(s):
    out=set()
    for start in [1,25]:
        for (k,i,h),(l,j,g)in conflicts(D,s,start,[('W1',32,57),('E2',37,62)]):
            out.add((i-32,h,j-37,g))
    return out
if __name__=='__main__':
    U=json.loads(f.with_name('lag_repair.json').read_bytes())['W1']['inputs'][3:28]
    for s in (37,38,39):
        r=pairs(s)
        print(s,len(r),[v for v in sorted(r)if U[v[0]]==v[1]and U[v[2]]==v[3]][:12])
