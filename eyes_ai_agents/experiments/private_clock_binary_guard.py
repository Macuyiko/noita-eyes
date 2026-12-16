"""Binary periodic additive clocks: repeat-only screen with private panel phase."""
from itertools import combinations
from pathlib import Path
import hashlib
import json
import numpy as np
from numba import njit
from private_clock_guard_exact import pass_panel

HERE=Path(__file__).resolve().parent
def masks(n):
    full=(1<<n)-1
    for m in range(1,full):
        v=m;ok=True
        for k in range(n):
            if v<m or full-v<m or (k and v==m):ok=False;break
            v=((v<<1)&full)|(v>>(n-1))
        if ok:yield m

@njit
def scan(n,ms,ts):
    survivors=0
    best=0
    sample=[]
    for m in ms:
        for a in range(1,82):
            steps=np.array([a+((m>>i)&1) for i in range(n)])
            walk=np.zeros(138+n,np.int64)
            for i in range(1,len(walk)):walk[i]=walk[i-1]+steps[(i-1)%n]
            bad=np.zeros(83,np.uint8)
            for s in steps:bad[s]=1;bad[-s%83]=1
            count=0
            for row in ts:
                good=False
                for ph in range(n):
                    if pass_panel(steps,walk,bad,ph,row):
                        good=True;break
                if not good:break
                count+=1
            best=max(best,count)
            if count==len(ts):
                survivors+=1
                if len(sample)<5:sample.append((m,a))
    return survivors,best,sample

def times(rows):
    return tuple(np.array([(t,s) for t,s in combinations(range(len(row)),2) if row[t]==row[s]],np.int64).reshape(-1,2) for row in rows)

def main():
    source=HERE.parent/'data/corpus.json'
    data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    names=('E3','W3','E2','W4','E4','E5','W1','W2','E1')
    ts=times([data[p] for p in names])
    rng=np.random.default_rng(1677)
    plants=[]
    for n in (3,5,7):
        steps=[17]*(n-1)+[22]
        rows=[];roots=[];phases=[]
        for p in names:
            deck=rng.permutation(83);root=deck.copy();phase=int(rng.integers(n));row=[]
            roots.append(root.tolist());phases.append(phase)
            for t in range(len(data[p])):
                row.append(int(deck[rng.integers(16)]))
                deck=np.roll(deck,-steps[(t+phase)%n])
            rows.append(row)
        assert scan(n,np.array(list(masks(n))),times(rows))[0]>0
        plants.append([steps,roots,phases])
    records=[]
    for n in range(2,17):
        ms=np.array(list(masks(n)))
        live,depth,examples=scan(n,ms,ts)
        records.append(dict(period=n,patterns=len(ms),schedules=81*len(ms),passes=live,examples=examples))
        print(n,len(ms),live,flush=True)
    constant=[(p,t,s,data[p][t]) for p in names for t,s in combinations(range(len(data[p])),2) if data[p][t]==data[p][s] and (s-t)%83 in (1,82)]
    result=dict(records=records,constant_certificates=constant,plant_keys_sha256=hashlib.sha256(json.dumps(plants).encode()).hexdigest(),
                scope='No PT ties, independent private phases/decks, arbitrary common head set, universal no doubles. Count of normalized schedules is loop count, potentially equivalent shifts for self-complementary necklaces. Passing repeat screen only.',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__),HERE/'private_clock_guard_exact.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(result))
if __name__=='__main__':main()
