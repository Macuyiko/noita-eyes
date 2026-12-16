"""Enumerate nearby selectors and certify optimum capacity by bundle packing."""
import hashlib
import json
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np
from numba import njit, prange, set_num_threads


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.previous_direction_homophony.run import PROFILES, PATTERNS, pack, chart, roots, classify

CORPUS=ROOT/"data/corpus.json"
PRIOR=ROOT/"experiments/previous_direction_homophony/result.json"
DEPENDENCY=ROOT/"experiments/previous_direction_homophony/run.py"
Q=83
PARTITIONS=[(axis,mask) for axis in range(3) for mask in range(2,32,2)]
# Twice each rational dual multiplier from the preceding audit.
DUAL=((0,0,1,1,1,2,2,2),(1,2,0,1,2,0,1,2))


def sha(data):
    return hashlib.sha256(data).hexdigest()


@njit(inline="always")
def ancestor(state,x):
    while state[x]!=x:
        state[x]=state[state[x]]
        x=state[x]
    return x


@njit(parallel=True)
def enumerate_all(ties,bases,changes):
    totals=np.empty((len(bases),len(changes),8),dtype=np.uint8)
    for i in prange(len(bases)):
        parent=np.empty(166,dtype=np.int16)
        selector=np.empty(Q,dtype=np.uint8)
        first=np.empty(166,dtype=np.uint8)
        second=np.empty(166,dtype=np.uint8)
        for j in range(len(changes)):
            selector[:]=bases[i]
            for k in range(3):
                if changes[j,k]>=0:
                    selector[changes[j,k]]^=1
            for k in range(166):
                parent[k]=k
            for prev,x,before,y in ties:
                a=ancestor(parent,selector[prev]*Q+x)
                b=ancestor(parent,selector[before]*Q+y)
                parent[a]=b
            first.fill(0)
            second.fill(0)
            for k in range(Q):
                a=ancestor(parent,k)
                b=ancestor(parent,k+Q)
                first[a]=min(2,first[a]+1+selector[k])
                second[b]=min(2,second[b]+2-selector[k])
            histogram=np.zeros(8,dtype=np.uint8)
            for k in range(166):
                index=3*first[k]+second[k]-1
                if index>=0:
                    histogram[index]+=1
            totals[i,j]=histogram
    return totals


def inputs(radius):
    picks=list(combinations(range(Q),radius))
    return np.array([(*p,*([-1]*(3-radius))) for p in picks],dtype=np.int16)


def state(axis,mask):
    return [(mask >> (x//(5**(2-axis))%5)) & 1 for x in range(Q)]


def ties_for(rows,edges):
    return np.array([[rows[a][i-1],rows[a][i],rows[b][j-1],rows[b][j]]
                     for a,i,b,j in edges],dtype=np.uint8)


def describe(k,picks):
    i,j=divmod(int(k),len(picks))
    return [*PARTITIONS[i],[int(x) for x in picks[j] if x>=0]]


def selector_for(description):
    axis,mask,flips=description
    selector=state(axis,mask)
    for x in flips:
        selector[x]^=1
    return selector


def record_key(rows,edges,description,uses):
    selector=selector_for(description)
    key={"selector":selector,"table":chart(classify(roots(rows,selector,edges),selector),uses)}
    return dict(key=key,key_sha256=sha(json.dumps(key,sort_keys=True).encode()))


def availability_witness(rows,edges,description):
    selector=selector_for(description)
    zero,one,both=[],[],[]
    observed={x for row in rows for x in
              [row[0], *(selector[a]*Q+b for a,b in zip(row,row[1:]))]}
    for component in roots(rows,selector,edges):
        banks={x//Q for x in component}
        (both if len(banks)==2 else zero if 0 in banks else one).append(component)
    zero.sort(key=lambda c:any(x in observed for x in c),reverse=True)
    one.sort(key=lambda c:any(x in observed for x in c),reverse=True)
    size=min(len(zero),len(one))
    bundles=both+[a+b for a,b in zip(zero[:size],reversed(one[:size]),strict=True)]
    table=[0]*(2*Q)
    for i,bundle in enumerate(bundles):
        for x in bundle:
            table[x]=i
    key={"selector":selector,"table":table}
    return dict(key=key,key_sha256=sha(json.dumps(key,sort_keys=True).encode()))


def canonical_selector(s):
    return bytes(x^s[0] for x in s)


def scan(rows,edges,radius,bases):
    picks=inputs(radius)
    census=enumerate_all(ties_for(rows,edges),bases,picks)
    flat=census.reshape(-1,8).astype(np.int16)
    left=flat[:,2]+flat[:,5]
    right=flat[:,0]+flat[:,1]
    both=flat[:,3]+flat[:,4]+flat[:,6]+flat[:,7]
    availability=both+np.minimum(left,right)
    duals=np.asarray(DUAL,dtype=np.int16)
    upper=np.minimum(availability,(flat@duals.T).min(axis=1)//2)
    best=-1
    winner=None
    winners=0
    winner_classes=set()
    tested={}
    for bound in range(int(upper.max()),-1,-1):
        if bound<best:
            break
        for k in np.flatnonzero(upper==bound):
            counts=tuple(map(int,flat[k]))
            if counts not in tested:
                optimum,uses,status=pack(counts)
                assert status=="OPTIMAL"
                tested[counts]=optimum,uses
            optimum,uses=tested[counts]
            if optimum>best:
                best,winners=optimum,0
                winner_classes.clear()
                winner=describe(k,picks)
                record=record_key(rows,edges,winner,uses)
            if optimum==best:
                winners+=1
                winner_classes.add(canonical_selector(selector_for(describe(k,picks))))
    high=int(availability.max())
    peak=np.flatnonzero(availability==high)
    chosen=describe(peak[0],picks)
    available_classes={canonical_selector(selector_for(describe(i,picks))) for i in peak}
    return dict(radius=radius,descriptions=len(flat),census_sha256=sha(census.tobytes()),
                availability=high,availability_winners=len(peak),availability_distinct=len(available_classes),
                availability_description=chosen,availability_witness=availability_witness(rows,edges,chosen),
                cheap_upper=int(upper.max()),maximum=best,winners=winners,distinct=len(winner_classes),
                integer_inventories=[dict(inventory=k,capacity=o,packing=p)
                                     for k,(o,p) in sorted(tested.items())],
                winner=winner,**record)


def main():
    set_num_threads(12)
    data=json.loads(CORPUS.read_bytes())
    rows=[data["full"][n] for n in data["names"]]
    old=json.loads(PRIOR.read_bytes())
    assert rows==old["results"]["eyes"]["rows"] and sum(map(len,rows))==1036
    assert list(map(len,old["links"]))==[85,33,60]
    edges=sum(old["links"],[])
    for price in DUAL:
        assert all(sum(n*w for n,w in zip(p,price,strict=True))>=2 for p in PATTERNS)
    bases=np.array([state(*p) for p in PARTITIONS],dtype=np.uint8)
    results={}
    for name in ("eyes","euler-770000","plant-0"):
        sample=old["results"][name]["rows"]
        result=[]
        for radius in range(4):
            item=scan(sample,edges,radius,bases)
            result.append(item)
            print(name,radius,item["availability"],item["maximum"],item["winners"],item["winner"],flush=True)
        results[name]=result
    out=dict(results=results,dual_twice=DUAL,profiles=PROFILES,patterns=PATTERNS,
             hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in (CORPUS,PRIOR,DEPENDENCY,Path(__file__))})
    (HERE/"result.json").write_text(json.dumps(out,indent=2),encoding="utf-8")


if __name__=="__main__":
    main()
