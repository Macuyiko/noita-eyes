"""Count maximal readable sets for each fixed pair of endpoint decisions."""
import itertools,json
from collections import defaultdict
from functools import lru_cache
import hashlib
from pathlib import Path
here=Path(__file__).resolve().parent
def graph(n,choice):
    edges=[set() for _ in range(n)]
    for i in range(n):
        j=((2-i if i in (0,2) and choice[i//2] else i)-1)%n
        edges[i].add(j);edges[j].add(i)
    return edges
def maximal(n,choice,lits):
    edges=graph(n,choice)
    force={abs(l)-1:int(l>0) for l in lits}
    # Boundary values leave only a chain from 4 to n-3. Check boundary
    # independence and domination after conditioning on its two neighbors.
    fixed=[0,1,2,3,n-2,n-1]
    result=[0]*(n+1)
    for bits in itertools.product((0,1),repeat=len(fixed)):
        values=dict(zip(fixed,bits))
        if any(values[i]!=force[i] for i in fixed if i in force):continue
        if any(values[i] and any(values.get(j,0) for j in edges[i]) for i in fixed):continue
        if any(not(values[i] or any(values[j] for j in edges[i])) for i in (0,1,2,n-1)):continue
        states={(values[2],values[3],sum(bits)):1}
        for i in range(4,n-1):
            nxt=defaultdict(int)
            for (prev2,prev,k),num in states.items():
                for v in (0,1):
                    if v!=values.get(i,v) or v!=force.get(i,v):continue
                    if prev*v or not(prev2 or prev or v):continue
                    nxt[prev,v,k+(0 if i in values else v)]+=num
            states=nxt
        for (prev2,prev,k),num in states.items():
            if prev2 or prev or values[n-1]:result[k]+=num
    return result
def brute(n,choice,lits):
    edges=graph(n,choice);counts=[0]*(n+1)
    for b in itertools.product((0,1),repeat=n):
        if not all(b[abs(l)-1]==int(l>0) for l in lits):continue
        if all((bool(b[i]) != any(b[j] for j in edges[i])) for i in range(n)):counts[sum(b)]+=1
    return counts
if __name__=="__main__":
    short=here/"guard_layout_short.json"
    masks=[c["lits"] for c in json.loads(short.read_bytes())["cores"]]
    report=[]
    for choice in itertools.product((False,True),repeat=2):
        for lits in ([],[1,4],[-3,5],[-5]):
            assert maximal(10,choice,lits)==brute(10,choice,lits)
        base= maximal(83,choice,[])
        x,y,z=[maximal(83,choice,ls) for ls in (*masks,masks[0]+masks[1])]
        union=[a+b-c for a,b,c in zip(x,y,z)]
        print(choice,sum(base),sum(union),base[37],union[37],flush=True)
        report.append(dict(endpoint_special=choice,maximal=base,excluded=union))
    (here/"guard_layout_maximal.json").write_text(json.dumps(dict(results=report,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (short,Path(__file__))}),indent=2))
