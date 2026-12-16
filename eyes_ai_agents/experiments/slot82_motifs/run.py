from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random

from numba import njit
import numpy as np

here = Path(__file__).resolve().parent
root = here.parents[1]
N = 83
CAP = 1000000


def pattern(row):
    ids = {}
    return tuple(ids.setdefault(eye,len(ids)) for eye in row)


@njit
def track(p,r):
    u = (p-r)%83
    return (p+(42 if u==1 else 1 if 2<=u<=41 else 2))%83


@njit
def search(raw,cap):
    n = len(raw)
    current = np.full((n+1,n),-1,dtype=np.int64)
    used = np.zeros(83,dtype=np.int64)
    reads = np.full(n,-1,dtype=np.int64)
    cursor = np.zeros(n+1,dtype=np.int64)
    fresh = np.zeros(n,dtype=np.int64)
    depth = 0
    visited = 1
    farthest = 0
    while depth>=0:
        if depth==n:
            return 1,visited,farthest,reads
        x = raw[depth]
        position = current[depth,x]
        q = cursor[depth]
        cursor[depth]+=1
        if position>=0 or depth==0:
            end = 1
            r = position if depth else 0
        else:
            # Two passes prefer reusing earlier input symbols.
            end = 166
            r = q%83
        if q>=end:
            cursor[depth]=0
            depth-=1
            if depth>=0:
                used[reads[depth]]-=1
            continue
        if end==166 and ((q<83)!=(used[r]>0)):
            continue
        if used[r]==0:
            blocked = False
            for d in range(1,4):
                if used[(r-d)%83]>0 or used[(r+d)%83]>0:
                    blocked=True
                    break
            if blocked:
                continue
        if position<0:
            collision = False
            for i in range(n):
                if current[depth,i]==r:
                    collision=True
                    break
            if collision:
                continue
        for i in range(n):
            p = current[depth,i]
            current[depth+1,i] = track(r,r) if i==x else track(p,r) if p>=0 else -1
        reads[depth]=r
        used[r]+=1
        depth+=1
        visited+=1
        farthest=max(farthest,depth)
        if visited>cap:
            return 2,visited,farthest,reads
    return 0,visited,farthest,reads


def literal(reads):
    left,right = list(range(83)),list(range(83))
    result = []
    for label in reads:
        at = right.index(label)
        result.append(left[at])
        left = left[at:]+left[:at]
        left.insert(41,left.pop(1))
        right = right[at+1:]+right[:at+1]
        right.append(right.pop(2))
    return pattern(result)


def main():
    rng = Random(548)
    sites = [0,4,8,13,23,40,56,70]
    control = literal([rng.choice(sites) for _ in range(16)])
    assert search(np.array(control),CAP)[0]==1
    assert search(np.array([0,1,0,1]),CAP)[0]==0
    source = root/"data/corpus.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    windows = defaultdict(list)
    for name,row in rows.items():
        for length in range(9,17):
            for lo in range(1,len(row)-length+1):
                values = row[lo:lo+length]
                if length-len(set(values))>=3:
                    windows[pattern(values)].append([name,lo,lo+length])
    output = []
    for target,locations in sorted(windows.items(),key=lambda x:(len(x[0]),x[0])):
        state,nodes,depth,reads = search(np.array(target),CAP)
        item = dict(pattern=target,locations=locations,
                    status=("UNSAT","SAT","UNKNOWN")[state],nodes=nodes,depth=depth)
        if state==1:
            key = reads.tolist()
            assert literal(key)==target
            active = sorted(set(key))
            assert len(active)==1 or all((b-a)%83>=4 for a,b in zip(active,active[1:]+active[:1]))
            item["reads"] = key
        output.append(item)
        if state!=1:
            print(item["status"],locations[0],nodes,depth,flush=True)
    paths = (source,here/"PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (here/"result.json").write_text(json.dumps(dict(cases=output,hashes=hashes),indent=2)+"\n")
    print({s:sum(x["status"]==s for x in output) for s in ("SAT","UNSAT","UNKNOWN")},flush=True)


if __name__=="__main__":
    main()
