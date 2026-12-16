"""Independent complete selector census and explicit codebook checks."""
import hashlib
import json
from collections import Counter
from itertools import combinations, product
from pathlib import Path

import numpy as np
from numba import njit, prange, set_num_threads
from scipy.optimize import Bounds, LinearConstraint, milp


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
Q=83
PARTS=[(axis,s) for axis in range(3) for s in range(2,32,2)]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def state(description):
    axis,pattern,changes=description
    digits=[int(np.base_repr(x,base=5).zfill(3)[axis]) for x in range(Q)]
    allowed=[n for n in range(5) if pattern & 2**n]
    return [int((digit in allowed) != (x in changes)) for x,digit in enumerate(digits)]


@njit(inline="always")
def find(link,x):
    while x!=link[x]:
        x=link[x]
    return x


@njit(parallel=True)
def census(edges, selectors, flips):
    counts=np.zeros((selectors.shape[0],flips.shape[0],8),dtype=np.uint8)
    for t in prange(selectors.shape[0]):
        owner=np.empty(166,dtype=np.int16)
        stat=np.empty((166,2),dtype=np.uint8)
        bits=np.empty(83,dtype=np.uint8)
        for trial in range(len(flips)):
            bits[:]=selectors[t]
            for x in flips[trial]:
                if x<Q:
                    bits[x]=1-bits[x]
            for i in range(166):
                owner[i]=i
            for eye0,before0,eye1,before1 in edges:
                left=find(owner,eye0+Q*bits[before0])
                right=find(owner,eye1+Q*bits[before1])
                owner[max(left,right)]=min(left,right)
            stat.fill(0)
            for s in range(2):
                for eye in range(Q):
                    a=find(owner,s*Q+eye)
                    stat[a,s]=min(2,stat[a,s]+(1 if s==bits[eye] else 2))
            for a in range(166):
                x,y=stat[a]
                if x or y:
                    counts[t,trial,3*x+y-1]+=1
    return counts


def keycheck(case,rows,groups,require_safe,expect):
    key=case["key"]
    assert sha(json.dumps(key,sort_keys=True).encode())==case["key_sha256"]
    chart=key["table"]
    bits=key["selector"]
    used=set(chart)
    assert len(used)==expect and len(bits)==83 and set(bits)<={0,1}
    assert used==set(chart[:Q])==set(chart[Q:])
    affected=[]
    for x in range(Q):
        bank=bits[x]
        available={chart[bank*Q+r] for r in range(Q) if r!=x}
        if available!=used:
            affected.append(x)
    if require_safe:
        assert not affected
    observed=[]
    for cut in (0,1):
        out=[]
        for raw in rows:
            prev=None
            panel=[]
            for x in raw[cut:]:
                s=0 if prev is None else bits[prev]
                word=chart[s*Q+x]
                options={y for y in range(Q) if y!=prev and chart[s*Q+y]==word}
                assert x in options
                panel.append(word)
                prev=x
            out.append(panel)
        assert all(out[a][i-cut]==out[b][j-cut] for g in groups for a,i,b,j in g)
        observed.append(len(set(sum(out,[]))))
    return dict(unsafe_predecessors=len(affected),observed_meanings=observed)


def independent_patterns():
    profiles=[p for p in product(range(3),repeat=2) if any(p)]
    result=[]
    for counts in product(range(3),repeat=8):
        sums=[sum(n*p[s] for n,p in zip(counts,profiles)) for s in (0,1)]
        if min(sums)<2:
            continue
        if any(n and min(total-sub for total,sub in zip(sums,p))>=2 for n,p in zip(counts,profiles)):
            continue
        result.append(counts)
    return result


def main():
    set_num_threads(12)
    raw=(HERE/"result.json").read_bytes()
    result=json.loads(raw)
    for file,digest in result["hashes"].items():
        assert sha((ROOT/file).read_bytes())==digest
    source=json.loads((ROOT/"experiments/previous_direction_homophony/result.json").read_bytes())
    target=json.loads((ROOT/"data/corpus.json").read_bytes())
    assert [target["full"][n] for n in target["names"]]==source["results"]["eyes"]["rows"]
    groups=source["links"]
    assert list(map(len,groups))==[85,33,60] and all(min(i,j)>1 for g in groups for a,i,b,j in g)
    profiles=[p for p in product(range(3),repeat=2) if any(p)]
    assert list(map(tuple,result["profiles"]))==profiles
    patterns=[tuple(p) for p in result["patterns"]]
    assert set(patterns)==set(independent_patterns())
    duals=np.array(result["dual_twice"],dtype=np.int16)
    assert (duals>=0).all() and (np.array(patterns)@duals.T>=2).all()
    selectors=np.array([state([axis,s,[]]) for axis,s in PARTS],dtype=np.uint8)
    count=0
    packs={}
    witness={}
    for name,cases in result["results"].items():
        rows=source["results"][name]["rows"]
        edges=np.array([(rows[a][i],rows[a][i-1],rows[b][j],rows[b][j-1])
                        for group in groups for a,i,b,j in group],dtype=np.uint8)
        for r,case in enumerate(cases):
            combos=list(combinations(range(Q),r))
            flips=np.array([(*combo,*([Q]*(3-r))) for combo in combos],dtype=np.uint8)
            table=census(edges,selectors,flips)
            assert sha(table.tobytes())==case["census_sha256"]
            flat=table.reshape(-1,8).astype(np.int16)
            assert case["descriptions"]==len(flat)
            a,b,c,d,e,f,g,h=flat.T
            availability=d+e+g+h+np.minimum(a+b,c+f)
            score=np.minimum(availability,(flat@duals.T).min(axis=1)//2)
            assert int(availability.max())==case["availability"]
            assert int(score.max())==case["cheap_upper"]==case["maximum"]
            top={}
            for item in case["integer_inventories"]:
                inv=tuple(item["inventory"]); target=item["capacity"]; used=item["packing"]
                assert sum(used)==target and all(k>=0 for k in used)
                assert np.all(np.array(patterns).T@np.array(used)<=inv)
                if inv not in packs:
                    matrix=np.array(patterns,dtype=float).T
                    ans=milp(-np.ones(len(patterns)),integrality=np.ones(len(patterns)),
                             bounds=Bounds(0,np.inf),constraints=LinearConstraint(matrix,-np.inf,inv))
                    assert ans.status==0 and round(-ans.fun)==round(-ans.mip_dual_bound)
                    packs[inv]=round(-ans.fun)
                assert packs[inv]==target
                top[inv]=target
            selected=[j for j in np.flatnonzero(score==case["maximum"])
                      if top[tuple(flat[j])]==case["maximum"]]
            offered=np.flatnonzero(availability==case["availability"])
            for indexes,quantity,distinct in ((selected,"winners","distinct"),
                                              (offered,"availability_winners","availability_distinct")):
                labels=[]
                for j in indexes:
                    i,p=divmod(int(j),len(combos))
                    s=state([*PARTS[i],combos[p]])
                    labels.append(bytes(x^s[0] for x in s))
                assert len(labels)==case[quantity] and len(set(labels))==case[distinct]
            assert state(case["winner"])==case["key"]["selector"]
            assert state(case["availability_description"])==case["availability_witness"]["key"]["selector"]
            witness[f"{name}-{r}"]=[keycheck(case,rows,groups,True,case["maximum"]),
                                    keycheck(case["availability_witness"],rows,groups,False,
                                             case["availability"])]
            count+=len(flat)
        print(name,flush=True)
    output=dict(status="PASS",result_sha256=sha(raw),audit_sha256=sha(Path(__file__).read_bytes()),
                description_checks=count,packings_checked=len(packs),witnesses=witness)
    (HERE/"audit.json").write_text(json.dumps(output,indent=2),encoding="utf-8")
    print(count,len(packs),flush=True)


if __name__=="__main__":
    main()
