from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from numba import njit

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"data/corpus.json"
plant_source = root/"experiments/chaocipher_slot82_exact/result.json"
N = 83
CAP = 60000000


def schedules(row):
    for cut in range(1,len(row)):
        left,right = cut-1,cut
        order,seen,score = [],set(),[]
        while left>=0 or right<len(row):
            options = []
            if left>=0:
                candidates = row[max(0,left-4):left+1][::-1]
                options.append((left,candidates))
            if right<len(row):
                options.append((right,row[right:right+5]))
            def priority(option):
                t,group = option
                return (group[0] in seen, sum(x in seen for x in group),
                        -len(set(group)),t>=cut)
            t,_ = max(options,key=priority)
            if t<cut:
                left-=1
            else:
                right+=1
            order.append(t)
            seen.add(row[t])
            score.append(len(seen))
        yield tuple(score),cut,order


def transport(r):
    return [(p+(42 if (p-r)%83==1 else 1 if 2<=(p-r)%83<=41 else 2))%83
            for p in range(83)]


advance = np.array([transport(r) for r in range(83)])
inverse = np.argsort(advance,axis=1)


@njit
def search(values,backward,parents,cap):
    length = len(values)
    deck = np.empty((length+1,83),dtype=np.int64)
    deck[0] = np.arange(83)
    reads = np.full(length,-1,dtype=np.int64)
    labels = np.full(83,-1,dtype=np.int64)
    owners = np.full(83,-1,dtype=np.int64)
    used = np.zeros(83,dtype=np.int64)
    undo = np.full(length,-1,dtype=np.int64)
    cursor = np.zeros(length+1,dtype=np.int64)
    visited = 1
    depth = 0
    farthest = 0
    while depth>=0:
        if depth==length:
            return 1,visited,farthest,reads,labels
        label = values[depth]
        token = owners[label]
        d = 2 if backward[depth] else 0
        parent = parents[depth]
        q = cursor[depth]
        cursor[depth]+=1
        if token!=-1 or depth==0:
            end = 1
            r = 0
            if depth and q==0:
                for j in range(83):
                    if deck[parent,j]==token:
                        r=(j-d)%83
                        break
        else:
            end = 166
            r = q%83
        if q>=end:
            cursor[depth]=0
            depth-=1
            if depth>=0:
                used[reads[depth]]-=1
                if undo[depth]!=-1:
                    labels[undo[depth]]=-1
                    owners[values[depth]]=-1
            continue
        if end==166 and ((q<83)!=(used[r]>0)):
            continue
        if used[r]==0:
            conflict = False
            for k in range(1,4):
                if used[(r+k)%83] or used[(r-k)%83]:
                    conflict=True
                    break
            if conflict:
                continue
        token = deck[parent,(r+d)%83]
        if labels[token]!=-1 and labels[token]!=label:
            continue
        undo[depth]=-1
        if labels[token]==-1:
            undo[depth]=token
            labels[token]=label
            owners[label]=token
        operation = advance if backward[depth] else inverse
        for i in range(83):
            deck[depth+1,i] = deck[parent,operation[r,i]]
        reads[depth]=r
        used[r]+=1
        depth+=1
        visited+=1
        farthest=max(depth,farthest)
        if visited>cap:
            return 2,visited,farthest,reads,labels
    return 0,visited,farthest,reads,labels


def physical(row,key,active):
    left,right = key.copy(),list(range(83))
    codes = []
    for eye in row:
        p = left.index(eye)
        if right[p] not in active:
            break
        codes.append(right[p])
        left = left[p:]+left[:p]
        left.insert(41,left.pop(1))
        right = right[p+1:]+right[:p+1]
        right.append(right.pop(2))
    return codes


def solve(row):
    _,cut,order = min(schedules(row))
    parents = []
    previous = [0,0]
    backward = [t<cut for t in order]
    for i,side in enumerate(backward,1):
        parents.append(previous[side])
        previous[side]=i
    print("boundary",cut,"first16",order[:16],flush=True)
    status,nodes,depth,reads,labels = search(np.array([row[t] for t in order]),
        np.array(backward),np.array(parents),CAP)
    result = dict(status=("UNSAT","SAT","UNKNOWN")[status],nodes=nodes,depth=depth,
                  cut=cut,order=order)
    if status==1:
        reads = dict(zip(order,reads.tolist()))
        unused = iter(sorted(set(range(83))-set(labels.tolist())))
        center = [next(unused) if x==-1 else int(x) for x in labels]
        initial = center.copy()
        for t in reversed(range(cut)):
            r = reads[t]
            initial = [initial[p] for p in advance[r]]
        active = sorted(set(reads.values()))
        expected = [reads[i] for i in range(len(row))]
        assert physical(row,initial,set(active))==expected
        result.update(key=initial,active=active,reads=expected)
    print(result["status"],nodes,depth,flush=True)
    return result


if __name__=="__main__":
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    sample = json.loads(plant_source.read_bytes())["plant_row"][:32]
    gate = solve(sample)
    results = {"plant":gate}
    if gate["status"]=="SAT":
        case = results["actual"] = solve(rows["W1"][1:])
        if case["status"]=="SAT":
            case["other_matches"] = {name:len(physical(row[1:],case["key"],set(case["active"])))
                                     for name,row in rows.items() if name!="W1"}
    paths = (source,plant_source,here/"PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (here/"result.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")
