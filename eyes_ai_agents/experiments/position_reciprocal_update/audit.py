"""Audit projective updates against independent literal 83-card decks."""
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

import numpy as np
from numba import njit, prange, set_num_threads


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83
# Find inverses by direct multiplication, independent of the scanned table.
INV = [next((j for j in range(P) if (i*j)%P==1),0) for i in range(P)]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def physical(rows,key):
    l,u,w=key
    codes=[]
    for raw in rows:
        deck=list(range(P))
        out=[]
        for x in raw:
            out.append(deck[x])
            moved=[deck[(l*inv+u*x+w)%P] for inv in INV]
            deck=moved
        codes.append(out)
    return codes


def score(rows,codes,cut):
    seen=set()
    counts=[Counter(),Counter()]
    for p,(raw,out) in enumerate(zip(rows,codes,strict=True)):
        for t,x in enumerate(raw):
            prefix=bytes(raw[:t+1])
            if t and t+cut>30 and prefix not in seen and out[t-1]!=out[t]:
                counts[p>=7][out[t-1],out[t]]+=1
            seen.add(prefix)
    a,b=counts
    return sum(n*(n-1)//2 for n in a.values()),sum(a[k]*n for k,n in b.items())


@njit
def union_count(links,codes,scope):
    parents=np.arange(P,dtype=np.uint8)
    count=P
    for a,b,g in links:
        if g and g!=scope and scope!=3:
            continue
        x,y=codes[a],codes[b]
        while x!=parents[x]:
            x=parents[x]
        while y!=parents[y]:
            y=parents[y]
        if x!=y:
            parents[max(x,y)]=min(x,y)
            count-=1
    return count


@njit(parallel=True)
def literal_search(raw, starts, mask, links, tables):
    ranks=np.empty((82,83,83),dtype=np.int32)
    caps=np.empty((82,83,83,4),dtype=np.uint8)
    for li in prange(82):
        deck=np.empty(P,dtype=np.uint8)
        other=np.empty(P,dtype=np.uint8)
        codes=np.empty(len(raw),dtype=np.uint8)
        counted=np.empty(P*P,dtype=np.int16)
        for u in range(P):
            for w in range(P):
                for p in range(len(starts)-1):
                    for slot in range(P):
                        deck[slot]=slot
                    for t in range(starts[p],starts[p+1]):
                        x=raw[t]
                        codes[t]=deck[x]
                        shift=(u*x+w)%P
                        for r in range(P):
                            other[r]=deck[tables[li,shift,r]]
                        deck,other=other,deck
                counted.fill(0)
                total=0
                for i in range(1,len(mask)):
                    a,b=codes[i-1],codes[i]
                    if mask[i] and a!=b:
                        e=P*a+b
                        total+=counted[e]
                        counted[e]+=1
                ranks[li,u,w]=total
                for scope in range(4):
                    caps[li,u,w,scope]=union_count(links,codes,scope)
    return ranks,caps


def lookup(rows,cut,groups):
    starts=np.cumsum([0,*map(len,rows)],dtype=np.int64)
    flat=np.array(sum(rows,[]),dtype=np.uint8)
    links=np.array([(starts[a]+i-cut,starts[b]+j-cut,g)
                    for g,edges in enumerate(groups) for a,i,b,j in edges],dtype=np.int64)
    return flat, starts, links


def main():
    set_num_threads(12)
    payload=(HERE/"result.json").read_bytes()
    result=json.loads(payload)
    for path,digest in result["hashes"].items():
        assert sha((ROOT/path).read_bytes())==digest
    corpus=json.loads((ROOT/"data/corpus.json").read_bytes())
    names=corpus["names"]
    target=[corpus["full"][n] for n in names]
    assert sum(map(len,target))==1036 and result["settings"]==564898 and result["gate"]
    fixtures=json.loads((ROOT/"experiments/short_lag_resync_audit/controls.json").read_bytes())
    known={f["seed"]:[f["full"][n] for n in names] for f in fixtures[:4]}
    expected = [[(1,k,1,k+30) for k in range(34,57)] +
                [(1,k,2,k+shift) for shift in (5,40) for k in range(34,57)] +
                [(1,k,0,k) for k in range(34,50)],
                [(7,k,8,k-1) for k in range(34,67)],
                [(6,k,p,k+shift) for p,shift in ((7,3),(8,1)) for k in range(68,98)]]
    assert [list(map(tuple,g)) for g in result["links"]]==expected
    tables=np.array([[(l*np.array(INV)+s)%P for s in range(P)]
                     for l in range(1,P)],dtype=np.uint8)
    counts={"shortlists":0,"literal_full_cases":0,"plant_cells":0}
    for name,case in result["cases"].items():
        rows,cut=case["rows"],case["cut"]
        assert list(map(len,rows))==[len(p)-cut for p in target]
        if name.startswith("eyes"):
            assert rows==[r[cut:] for r in target]
        if name.startswith("control"):
            assert rows==[r[cut:] for r in known[int(name.split("-")[-1])]]
        truth=case.get("truth")
        if truth:
            assert truth["codes"]==physical(rows,truth["key"])
            assert truth["chart_sha256"]==sha("".join(truth["chart"]).encode())
            for seq,raw,text in zip(truth["codes"],rows,truth["plaintext"],strict=True):
                assert all(a!=b for a,b in zip(raw,raw[1:]))
                assert "".join(truth["chart"][x] for x in seq)==text
                deck=list(range(P))
                l,u,w=truth["key"]
                for code,r in zip(seq,raw,strict=True):
                    assert deck.index(code)==r
                    deck=[deck[q] for q in tables[l-1,(u*r+w)%P]]
                counts["plant_cells"]+=len(raw)
        for e in case.get("shortlist",()):
            assert e["key_sha256"]==sha(bytes(e["key"]))
            assert score(rows,physical(rows,e["key"]),cut)==(e["score"],e["transfer"])
            counts["shortlists"]+=1
        if name.startswith("capacity-plant"):
            data,starts,links=lookup(rows,cut,expected)
            out=np.array(sum(truth["codes"],[]),dtype=np.uint8)
            assert [union_count(links,out,g) for g in range(4)]==case["true_capacity"]
            assert all(truth["plaintext"][a][i-cut]==truth["plaintext"][b][j-cut]
                       for g in expected for a,i,b,j in g)
        if name.startswith("eyes"):
            data,starts,links=lookup(rows,cut,expected)
            seen=set()
            keep=[]
            for row in rows[:7]:
                for i in range(len(row)):
                    p=bytes(row[:i+1])
                    keep.append(bool(i and i+cut>30 and p not in seen))
                    seen.add(p)
            ranked,caps=literal_search(data,starts,np.array(keep,dtype=np.bool_),links,tables)
            assert sha(ranked.tobytes())==case["score_sha256"]
            assert sha(caps.tobytes())==case["capacity_sha256"]
            flat=caps.reshape(-1,4)
            assert flat.max(axis=0).tolist()==case["maxima"]
            assert (flat>=27).sum(axis=0).tolist()==case["keys_27"]
            assert (flat>=37).sum(axis=0).tolist()==case["keys_37"]
            counts["literal_full_cases"]+=1
            print("literal exhaustive",name,case["maxima"],flush=True)
    receipt=dict(status="PASS",result_sha256=sha(payload),audit_sha256=sha(Path(__file__).read_bytes()),
                 **counts)
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print(receipt,flush=True)


if __name__=="__main__":
    main()
