"""Check every 27-meaning candidate for chart-independent forced runs."""
import hashlib
import json
import re
import sys
from itertools import groupby
from pathlib import Path

import numpy as np
from numba import njit, prange, set_num_threads


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.previous_direction_exceptions.run import enumerate_all, inputs, PARTITIONS, state, ties_for

CORPUS=ROOT/"data/corpus.json"
PRIOR=ROOT/"experiments/previous_direction_homophony/result.json"
EXCEPTIONS=ROOT/"experiments/previous_direction_exceptions/result.json"
KERNEL=ROOT/"experiments/previous_direction_exceptions/run.py"
EN=ROOT/"experiments/english_grimm_source/en_space.txt"
FI=ROOT/"experiments/homophonic_language/resources/fi.txt"
Q=83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def available_if(changed):
    a,b,c,d,e,f,g,h=changed.reshape(-1,8).astype(np.int16).T
    return d+e+g+h+np.minimum(a+b,c+f)


def candidates(rows,edges):
    selectors=np.array([state(*desc) for desc in PARTITIONS],dtype=np.uint8)
    all_seen={}
    count=[]
    for radius in range(4):
        picks=inputs(radius)
        book=enumerate_all(ties_for(rows,edges),selectors,picks)
        scores=available_if(book)
        keep=np.flatnonzero(scores>=26)
        count.append([int((scores==26).sum()),int((scores>=27).sum())])
        for k in keep:
            i,j=divmod(int(k),len(picks))
            bits=selectors[i].copy()
            chosen=[int(x) for x in picks[j] if x>=0]
            for x in chosen:
                bits[x]^=1
            bits^=bits[0]
            encoded=bytes(bits)
            if encoded in all_seen:
                assert all_seen[encoded]["original"]==int(scores[k])
            else:
                all_seen[encoded]=dict(description=[*PARTITIONS[i],chosen],
                                       selector=list(encoded),original=int(scores[k]))
    return list(all_seen.values()),count


@njit(inline="always")
def root(parent,x):
    while parent[x]!=x:
        parent[x]=parent[parent[x]]
        x=parent[x]
    return x


@njit
def summary(selection,cells,starts,ties,skip):
    parent=np.arange(166,dtype=np.int16)
    for i,(pred0,out0,pred1,out1) in enumerate(ties):
        if i!=skip:
            a=root(parent,Q*selection[pred0]+out0)
            b=root(parent,Q*selection[pred1]+out1)
            parent[a]=b
    state=np.zeros(166,dtype=np.uint8)
    for i in range(166):
        state[root(parent,i)] |= 1<<(i//Q)
    seen=np.zeros(166,dtype=np.int16)
    best,panel,at=0,-1,-1
    for p in range(len(starts)-1):
        last,run=-1,0
        for t in range(starts[p]+2,starts[p+1]):
            r=root(parent,Q*selection[cells[t-1]]+cells[t])
            seen[r]+=1
            run=run+1 if r==last else 1
            if run>best:
                best,panel,at=run,p,t-starts[p]-run+1
            last=r
    cap=np.count_nonzero(state==3)+min(np.count_nonzero(state==1),np.count_nonzero(state==2))
    return cap,best,np.max(seen),panel,at


@njit(parallel=True)
def evaluate(bits,cells,starts,ties,repair):
    n=len(ties)+1 if repair else 1
    out=np.empty((len(bits),n,5),dtype=np.int16)
    for i in prange(len(bits)):
        for j in range(n):
            cap,run,size,panel,at=summary(bits[i],cells,starts,ties,j-1)
            out[i,j,0]=cap
            out[i,j,1]=run
            out[i,j,2]=size
            out[i,j,3]=panel
            out[i,j,4]=at
    return out


def trials(rows,records,edges,repair=True):
    data=np.array(sum(rows,[]),dtype=np.uint8)
    starts=np.cumsum([0,*map(len,rows)],dtype=np.int64)
    tied=ties_for(rows,edges)
    if not records:
        return np.zeros((0,len(tied)+1,5),dtype=np.int16)
    bits=np.array([r["selector"] for r in records],dtype=np.uint8)
    return evaluate(bits,data,starts,tied,repair)


def brief(matrix,records,column_bounds):
    sub=matrix[:,column_bounds[0]:column_bounds[1]]
    admitted=np.argwhere(sub[:,:,0]>=27)
    if not len(admitted):
        return dict(admitted=0,selectors=0)
    measures=sub[admitted[:,0],admitted[:,1]]
    selected=[]
    for column in (1,2):
        m=int(np.argmin(measures[:,column]))
        i,j=admitted[m]
        selected.append(dict(value=int(measures[m,column]),selector=records[int(i)],
                             removed=int(j)+column_bounds[0]-1,metrics=measures[m].tolist()))
    return dict(admitted=len(admitted),selectors=len(set(admitted[:,0])),minimum_longest_run=selected[0],
                minimum_largest_class=selected[1],maxima=measures.max(axis=0).tolist())


def literal_source(path):
    raw=path.read_text(encoding="utf-8-sig").upper()
    if path==FI:
        start=re.search(r"^\*\*\* START OF .*?\*\*\*\s*$",raw,re.M)
        end=re.search(r"^\*\*\* END OF .*?\*\*\*\s*$",raw,re.M)
        assert start and end
        raw=raw[start.end():end.start()]
    return " ".join(re.sub(r"[^A-ZÅÄÖ]+"," ",raw).split())


def literal_stats(row):
    return max((len(list(g)) for x,g in groupby(row)),default=0)


def main():
    set_num_threads(12)
    corpus=json.loads(CORPUS.read_bytes())
    raw=[corpus["full"][n] for n in corpus["names"]]
    baseline=json.loads(PRIOR.read_bytes())
    assert raw==baseline["results"]["eyes"]["rows"] and sum(map(len,raw))==1036
    all_links=baseline["links"]
    links=sum(all_links,[])
    assert len(links)==178 and all(min(i,j)>1 for a,i,b,j in links)
    results={}
    for name in ("eyes","euler-770000"):
        rows=baseline["results"][name]["rows"]
        eligible,counts=candidates(rows,links)
        matrix=trials(rows,eligible,links)
        assert all(r["original"]==matrix[i,0,0] for i,r in enumerate(eligible))
        results[name]=dict(candidates=eligible,prefilter_counts=counts,matrix_sha256=sha(matrix.tobytes()),
                           full=brief(matrix,eligible,(0,1)),drop_one=brief(matrix,eligible,(1,len(links)+1)))
        if name=="eyes":
            original=[c for c in eligible if c["original"]>=27]
            assert len(original)==23
            early=trials(rows,original,all_links[0],False)[:,0]
            results[name]["early_only"]=[early.min(axis=0).tolist(),early.max(axis=0).tolist()]
        print(name,"eligible",len(eligible),results[name]["full"],results[name]["drop_one"],flush=True)
    plants={}
    for name in ("plant-0","plant-1"):
        fixture=baseline["results"][name]
        axis,pattern=fixture["truth"]["key"]["partition"]
        test=[dict(selector=state(axis,pattern))]
        out=trials(fixture["rows"],test,links,False)[0,0]
        literal=max(literal_stats(x[2:]) for x in fixture["truth"]["meaning"])
        assert int(out[1])<=literal
        plants[name]=dict(forced=out.tolist(),literal_longest=literal)
        print(name,plants[name],flush=True)
    references={}
    for path in (EN,FI):
        text=literal_source(path)
        references[path.name]=dict(length=len(text),maximum_run=literal_stats(text))
    inputs_used=(CORPUS,PRIOR,EXCEPTIONS,KERNEL,EN,FI,Path(__file__))
    result=dict(results=results,physical=plants,references=references,scored_cells=1018,
                hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in inputs_used})
    (HERE/"result.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(references,flush=True)


if __name__=="__main__":
    main()
