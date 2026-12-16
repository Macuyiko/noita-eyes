"""Independent prefilter and forced-run calculation, including every one-tie repair."""
import hashlib
import json
import re
import sys
from itertools import combinations, groupby
from pathlib import Path

import numpy as np
from numba import njit, prange, set_num_threads

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.previous_direction_exceptions.audit import census, state, PARTS

Q=83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def prefilter(rows,links):
    candidates={}
    selectors=np.array([state([a,b,[]]) for a,b in PARTS],dtype=np.uint8)
    edges=np.array([(rows[a][i],rows[a][i-1],rows[b][j],rows[b][j-1])
                    for a,i,b,j in links],dtype=np.uint8)
    steps=[]
    for radius in range(4):
        masks=list(combinations(range(Q),radius))
        trials=np.array([(*m,*([Q]*(3-radius))) for m in masks],dtype=np.uint8)
        arr=census(edges,selectors,trials).reshape(-1,8).astype(np.int16)
        a,b,c,d,e,f,g,h=arr.T
        cap=d+e+g+h+np.minimum(a+b,c+f)
        steps.append([int((cap==26).sum()),int((cap>=27).sum())])
        for k in np.flatnonzero(cap>=26):
            i,j=divmod(int(k),len(masks))
            label=[*PARTS[i],list(masks[j])]
            bits=state(label)
            normalized=bytes(x^bits[0] for x in bits)
            candidates.setdefault(normalized,dict(description=label,selector=list(normalized),
                                                   original=int(cap[k])))
    return list(candidates.values()),steps


@njit
def walk_parent(parent,i):
    while i!=parent[i]:
        i=parent[i]
    return i


@njit(parallel=True)
def metric(selectors,raw,start,indices,repairs):
    extent=len(indices)+1 if repairs else 1
    out=np.empty((len(selectors),extent,5),dtype=np.int16)
    for key in prange(len(selectors)):
        seq=np.empty(len(raw),dtype=np.int16)
        translated_edges=np.empty((len(indices),2),dtype=np.int16)
        for p in range(len(start)-1):
            for t in range(start[p]+2,start[p+1]):
                seq[t]=Q*selectors[key,raw[t-1]]+raw[t]
        for q,(a,b) in enumerate(indices):
            translated_edges[q,0]=seq[a]
            translated_edges[q,1]=seq[b]
        for j in range(extent):
            owner=np.arange(166,dtype=np.int16)
            for index,(a,b) in enumerate(translated_edges):
                if index!=j-1:
                    x,y=walk_parent(owner,a),walk_parent(owner,b)
                    owner[max(x,y)]=min(x,y)
            roots=np.empty(166,dtype=np.int16)
            bank=np.zeros(166,dtype=np.uint8)
            for i in range(166):
                label=walk_parent(owner,i)
                roots[i]=label
                bank[label]|=1<<(i//Q)
            capacity=(bank==3).sum()+min((bank==1).sum(),(bank==2).sum())
            totals=np.zeros(166,dtype=np.int16)
            longest,which,at=0,-1,-1
            for p in range(len(start)-1):
                begin=start[p]+2
                while begin<start[p+1]:
                    c=roots[seq[begin]]
                    after=begin+1
                    while after<start[p+1] and roots[seq[after]]==c:
                        after+=1
                    totals[c]+=after-begin
                    if after-begin>longest:
                        longest,which,at=after-begin,p,begin-start[p]
                    begin=after
            out[key,j,0]=capacity
            out[key,j,1]=longest
            out[key,j,2]=totals.max()
            out[key,j,3]=which
            out[key,j,4]=at
    return out


def measure(rows,select,links,repair):
    starts=[0]
    for row in rows:
        starts.append(starts[-1]+len(row))
    idx=[(starts[a]+i,starts[b]+j) for a,i,b,j in links]
    return metric(np.array(select,dtype=np.uint8).reshape(-1,83),np.array(sum(rows,[]),dtype=np.uint8),
                  np.array(starts,dtype=np.int64),np.array(idx,dtype=np.int64),repair)


def grade(record,table,listings,offset):
    legal=[(i,j) for i,line in enumerate(table) for j,t in enumerate(line) if t[0]>=27]
    assert len(legal)==record["admitted"]
    assert len({i for i,j in legal})==record["selectors"]
    if not legal:
        return
    assert record["maxima"]==np.array([table[i,j] for i,j in legal]).max(axis=0).tolist()
    for col,name in ((1,"minimum_longest_run"),(2,"minimum_largest_class")):
        value=record[name]
        expected=min(table[i,j,col] for i,j in legal)
        assert value["value"]==expected
        row=listings.index(value["selector"])
        col_index=value["removed"]+1-offset
        assert (row,col_index) in legal
        assert table[row,col_index].tolist()==value["metrics"] and value["metrics"][col]==expected


def run_length(sequence):
    return max((sum(1 for _ in run) for _,run in groupby(sequence)),default=0)


def main():
    set_num_threads(12)
    raw=(HERE/"result.json").read_bytes()
    result=json.loads(raw)
    for file,digest in result["hashes"].items():
        assert sha((ROOT/file).read_bytes())==digest
    source=json.loads((ROOT/"experiments/previous_direction_homophony/result.json").read_bytes())
    target=json.loads((ROOT/"data/corpus.json").read_bytes())
    assert source["results"]["eyes"]["rows"]==[target["full"][name] for name in target["names"]]
    assert sum(len(r)-2 for r in source["results"]["eyes"]["rows"])==result["scored_cells"]==1018
    g=source["links"]
    assert sorted(map(len,g))==[33,60,85] and all(min(i,j)>=2 for a,i,b,j in sum(g,[]))
    checked=0
    cases={}
    for name,case in result["results"].items():
        rows=source["results"][name]["rows"]
        listed,counts=prefilter(rows,sum(g,[]))
        assert listed==case["candidates"] and counts==case["prefilter_counts"]
        matrix=measure(rows,[r["selector"] for r in listed],sum(g,[]),True)
        assert sha(matrix.tobytes())==case["matrix_sha256"]
        assert [r["original"] for r in listed]==matrix[:,0,0].tolist()
        grade(case["full"],matrix[:,:1],listed,0)
        grade(case["drop_one"],matrix[:,1:],listed,1)
        if name=="eyes":
            chosen=[item["selector"] for item in listed if item["original"]>=27]
            m=measure(rows,chosen,g[0],False)[:,0]
            assert case["early_only"]==[m.min(axis=0).tolist(),m.max(axis=0).tolist()]
        checked+=matrix.shape[0]*matrix.shape[1]
        cases[name]=len(listed)
        print(name,len(listed),flush=True)
    for name,rec in result["physical"].items():
        plant=source["results"][name]
        chart=plant["truth"]["key"]
        bits=state([*chart["partition"],[]])
        chart=chart["chart"]
        plaintext=[[chart[x if i==0 else Q*bits[r[i-1]]+x] for i,x in enumerate(r)]
                   for r in plant["rows"]]
        assert plaintext==plant["truth"]["meaning"]
        literal=max(run_length(p[2:]) for p in plaintext)
        assert rec["literal_longest"]==literal
        vals=measure(plant["rows"],[bits],sum(g,[]),False)[0,0].tolist()
        assert vals==rec["forced"] and vals[1]<=literal
    refs=[ROOT/"experiments/english_grimm_source/en_space.txt",
          ROOT/"experiments/homophonic_language/resources/fi.txt"]
    for file in refs:
        text=file.read_text(encoding="utf-8-sig").upper()
        if file.name=="fi.txt":
            lines=text.splitlines()
            start=next(i for i,l in enumerate(lines) if l.startswith("*** START OF"))
            end=next(i for i,l in enumerate(lines) if l.startswith("*** END OF"))
            text=" ".join(lines[start+1:end])
        normalized=" ".join(re.findall("[A-ZÅÄÖ]+",text))
        assert result["references"][file.name]==dict(length=len(normalized),maximum_run=run_length(normalized))
    receipt=dict(status="PASS",result_sha256=sha(raw),audit_sha256=sha(Path(__file__).read_bytes()),
                 description_checks=2*45*sum(len(list(combinations(range(Q),i))) for i in range(4)),
                 compiled_repairs_including_no_deletion=checked,candidates=cases)
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print(receipt,flush=True)


if __name__=="__main__":
    main()
