"""Full reciprocal-update scan with a projective factorization."""
import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from numba import njit, prange, set_num_threads


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.position_affine_update.run import mask, score_pairs

CORPUS = ROOT / "data/corpus.json"
PROSE = ROOT / "experiments/english_grimm_source/en_space.txt"
CONTROL = ROOT / "experiments/short_lag_resync_audit/controls.json"
Q = 83
INV = np.array([0, *(pow(i,-1,Q) for i in range(1,Q))], dtype=np.int64)


def sha(b):
    return hashlib.sha256(b).hexdigest()


@njit(inline="always")
def ratio(numerator, denominator):
    d = denominator % Q
    return numerator*INV[d]%Q if d else Q


@njit
def decode(packed, starts, key, codes):
    lam,u,w=key
    for p in range(len(starts)-1):
        a,b,c,d=1,0,0,1
        chart=np.arange(Q+1,dtype=np.uint8)
        for i in range(starts[p],starts[p+1]):
            x=packed[i]
            codes[i]=chart[ratio(a*x+b,c*x+d)]
            shift=(u*x+w)%Q
            after_a,after_c=(a*shift+b)%Q,(c*shift+d)%Q
            m,n=ratio(a,c),ratio(after_a,after_c)
            chart[m],chart[n]=chart[n],chart[m]
            a,b,c,d=after_a,a*lam%Q,after_c,c*lam%Q


@njit(inline="always")
def root(parents,i):
    while parents[i]!=i:
        parents[i]=parents[parents[i]]
        i=parents[i]
    return i


@njit
def remaining(codes,edges,scope):
    parent=np.arange(Q,dtype=np.uint8)
    cap=Q
    for a,b,group in edges:
        if group and group!=scope and scope!=3:
            continue
        x,y=root(parent,codes[a]),root(parent,codes[b])
        if x!=y:
            parent[x]=y
            cap-=1
    return cap


@njit(parallel=True)
def exhaustive(raw,starts,keep,edges,rank):
    scores=np.zeros((82,Q,Q),dtype=np.int32)
    capacity=np.zeros((82,Q,Q,4),dtype=np.uint8)
    for l in prange(82):
        codes=np.empty(raw.size,dtype=np.uint8)
        counts=np.empty(Q*Q,dtype=np.uint16)
        for u in range(Q):
            for w in range(Q):
                decode(raw,starts,(l+1,u,w),codes)
                if rank:
                    counts.fill(0)
                    score=0
                    for i in range(1,min(keep.size,len(codes))):
                        if keep[i] and codes[i-1]!=codes[i]:
                            pos=Q*codes[i-1]+codes[i]
                            score+=counts[pos]
                            counts[pos]+=1
                    scores[l,u,w]=score
                if edges.size:
                    for scope in range(4):
                        capacity[l,u,w,scope]=remaining(codes,edges,scope)
    return scores,capacity


def pack(rows,key):
    starts=np.cumsum([0,*map(len,rows)],dtype=np.int64)
    packed=np.array(sum(rows,[]),dtype=np.int64)
    codes=np.empty(len(packed),dtype=np.uint8)
    decode(packed,starts,tuple(key),codes)
    return [codes[a:b].tolist() for a,b in zip(starts,starts[1:])]


def controls(text,lengths,start,seed,key,cut,groups=None):
    chart=[c for c in sorted(set(text)) for _ in range(2)]
    common=[c for c,_ in Counter(text[:40_000]).most_common(10)]
    chart+=common*2+common[:9]
    gen=random.Random(seed)
    gen.shuffle(chart)
    starts=np.cumsum([0,*lengths]).tolist()
    chosen=list(text[start:start+starts[-1]])
    if groups:
        for edges in groups:
            for a,i,b,j in edges:
                # These frozen ties share a source or have disjoint target cells.
                chosen[starts[b]+j-cut]=chosen[starts[a]+i-cut]
    l,u,w=key
    rows,codes,plaintext=[],[],[]
    for a,b in zip(starts,starts[1:]):
        deck=list(range(Q))
        raw,inner=[],[]
        for c in chosen[a:b]:
            r=gen.choice([r for r,x in enumerate(deck) if chart[x]==c and
                          (not raw or r!=raw[-1])])
            raw.append(r)
            inner.append(deck[r])
            deck=[deck[(l*int(z)+u*r+w)%Q] for z in INV]
        rows.append(raw)
        codes.append(inner)
        plaintext.append("".join(chosen[a:b]))
    if groups:
        assert all(plaintext[a][i-cut]==plaintext[b][j-cut] for g in groups for a,i,b,j in g)
    return rows,dict(key=key, chart=chart, chart_sha256=sha("".join(chart).encode()),
                     plaintext=plaintext, codes=codes, seed=seed)


def digest(array):
    return sha(array.tobytes())


def examine(rows,cut,groups,rank,truth=None):
    result=dict(rows=rows,cut=cut)
    do_capacity=groups is not None
    use=rows if do_capacity else rows[:7]
    starts=np.cumsum([0,*map(len,use)],dtype=np.int64)
    edges=np.array([(starts[a]+i-cut,starts[b]+j-cut,g)
                    for g,entries in enumerate(groups or ()) for a,i,b,j in entries],dtype=np.int64).reshape(-1,3)
    keep=mask(rows,cut)
    values,capacity=exhaustive(np.array(sum(use,[]),dtype=np.int64),starts,
                               np.array(sum(keep[:7],[]),dtype=np.bool_),edges,rank)
    if rank:
        vals=values.ravel()
        order=np.argsort(-vals,kind="stable")[:16]
        result.update(score_sha256=digest(values),ties=int(np.sum(vals==vals[order[0]])),shortlist=[])
        for i in order:
            l,v=divmod(int(i),Q*Q)
            u,w=divmod(v,Q)
            key=[l+1,u,w]
            decoded=pack(rows,key)
            train=score_pairs(decoded[:7],keep[:7])
            reserve=score_pairs(decoded[7:],keep[7:])
            assert int(vals[i])==sum(n*(n-1)//2 for n in train.values())
            item=dict(key=key,key_sha256=sha(bytes(key)),score=int(vals[i]),
                      transfer=sum(n*train[k] for k,n in reserve.items()))
            if truth:
                item["reserve_exact"]=sum(x==y for a,b in zip(decoded[7:],truth["codes"][7:],strict=True)
                                         for x,y in zip(a,b,strict=True))
            result["shortlist"].append(item)
    if do_capacity:
        flat=capacity.reshape(-1,4)
        result.update(capacity_sha256=digest(capacity), maxima=flat.max(axis=0).tolist(),
                      keys_27=(flat>=27).sum(axis=0).tolist(),keys_37=(flat>=37).sum(axis=0).tolist())
        if truth:
            l,u,w=truth["key"]
            result["true_capacity"]=capacity[l-1,u,w].tolist()
    if truth:
        result["truth"]=truth
    return result


def main():
    set_num_threads(12)
    obj=json.loads(CORPUS.read_bytes())
    full=[obj["full"][n] for n in obj["names"]]
    assert list(map(len,full))==[99,103,118,102,137,124,119,120,114]
    text=" ".join(PROSE.read_text(encoding="utf-8").upper().split())
    prereq=ROOT/"experiments/position_affine_update/capacity.json"
    groups=json.loads(prereq.read_bytes())["links"]
    cases={}
    for cut,(offset,key) in enumerate(((235_000,[1,54,72]),(258_000,[47,32,66]))):
        lengths=[len(r)-cut for r in full]
        rows,truth=controls(text,lengths,offset,113600+cut,key,cut)
        case=examine(rows,cut,None,True,truth)
        print("rank plant",cut,case["shortlist"][0],case["ties"],flush=True)
        cases[f"rank-plant-{cut}"]=case
        rows,truth=controls(text,lengths,offset+15_000,113610+cut,[key[0]+2,key[1]+1,key[2]+3],cut,groups)
        case=examine(rows,cut,groups,False,truth)
        print("capacity plant",cut,case["maxima"],case["keys_27"],case["true_capacity"],flush=True)
        cases[f"capacity-plant-{cut}"]=case
    plants=[x for n,x in cases.items() if n.startswith("rank")]
    gate=all(p["shortlist"][0]["key"]==p["truth"]["key"] and p["ties"]==1 and
             p["shortlist"][0]["reserve_exact"]==sum(map(len,p["rows"][7:])) for p in plants)
    selected=json.loads(CONTROL.read_bytes())[:4]
    assert [c["seed"] for c in selected]==list(range(770000,770004))
    for cut in (0,1):
        rows=[r[cut:] for r in full]
        case=examine(rows,cut,groups,gate)
        print("eyes",cut,case["maxima"],case["keys_27"],case.get("shortlist",[None])[0],flush=True)
        cases[f"eyes-{cut}"]=case
        if gate:
            for fixture in selected:
                rows=[fixture["full"][name][cut:] for name in obj["names"]]
                case=examine(rows,cut,None,True)
                print("control",cut,fixture["seed"],case["shortlist"][0],flush=True)
                cases[f"control-{cut}-{fixture['seed']}"]=case
    inputs=(CORPUS,PROSE,CONTROL,prereq,Path(__file__),ROOT/"experiments/position_affine_update/run.py")
    output=dict(gate=gate,settings=82*83**2,links=groups,cases=cases,
                hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in inputs})
    (HERE/"result.json").write_text(json.dumps(output,indent=2),encoding="utf-8")


if __name__=="__main__":
    main()
