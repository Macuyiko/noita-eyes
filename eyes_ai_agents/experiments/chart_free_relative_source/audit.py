"""Factorization audit, literal source checks, and the surviving opening domains."""
import hashlib
import json
import random
import sys
from collections import Counter,defaultdict
from itertools import product
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.relative_rank_feedback.audit import chartset, read_book, INV, BOOKS
from experiments.homophonic_context_source.audit import join_exact


def sha(data):
    return hashlib.sha256(data).hexdigest()


def algebra(a,b,d,x,mode):
    if x==a:
        return ("zero",)
    if x==d and mode=="projective":
        return ("infinity",)
    terms=[(x,a,1),(a,b,-1)] if mode=="ratio" else [
        (x,a,1),(b,d,1),(x,d,-1),(b,a,-1)]
    factors=Counter()
    sign=1
    for left,right,degree in terms:
        factors[min(left,right),max(left,right)]+=degree
        if left>right:
            sign=-sign
    return (sign,tuple(sorted((a,b,k) for (a,b),k in factors.items() if k)))


def conventional(a,b,d,x,mode):
    if x==a:
        return (-1,0)
    if x==b:
        return (-1,82 if mode=="ratio" else 1)
    if mode=="ratio":
        return (a,b,x)
    if x==d:
        return (-1,83)
    vs=[(x,b,a,d),(b,x,d,a),(a,d,x,b),(d,a,b,x)]
    return sorted(vs)[0]


def describe(rows,mode,cut):
    records=[]
    starts=[]
    ids={}
    inverse={}
    for row in rows:
        current=[]
        for t in range(4,len(row)):
            history=[]
            for old in reversed(row[cut:t]):
                if old not in history:
                    history.append(old)
                if len(history)==3:
                    break
            if len(history)<3:
                continue
            x=row[t]
            key=conventional(*history,x,mode)
            formal=algebra(*history,x,mode)
            assert ids.setdefault(formal,key)==key and inverse.setdefault(key,formal)==formal
            current.append((key,(*history,x)))
        starts.append(len(row)-len(current))
        records.append(current)
    return records,starts


def maps(records):
    profiles=[]
    for row in records:
        index=defaultdict(list)
        for i,(k,_) in enumerate(row):
            index[k].append(i)
        profiles.append(index)
    return profiles


def verify_case(case,records,source):
    prof=maps(records)
    token=np.frombuffer(source.encode("utf-32-le"),dtype="<u4")
    all_positions=defaultdict(set)
    domains=[]
    for panel in prof:
        n=sum(map(len,panel.values()))
        starts=np.arange(len(token)-n+1,dtype=np.int32)
        for k,indices in panel.items():
            all_positions[k].update(indices)
            for a,b in zip(indices,indices[1:]):
                starts=starts[token[starts+a]==token[starts+b]]
        domains.append(starts.tolist())
    assert list(map(len,domains))==case["original"]
    joint=np.arange(len(token)-max(map(len,records))+1,dtype=np.int32)
    for indices in all_positions.values():
        order=sorted(indices)
        for a,b in zip(order,order[1:]):
            joint=joint[token[joint+a]==token[joint+b]]
    assert len(joint)==case["common_count"] and sha(joint.astype("<i4").tobytes())==case["common_sha256"]
    for a,b,n,m,next_a,next_b in case["reductions"]:
        assert [len(domains[a]),len(domains[b])]==[n,m]
        overlap=sorted(prof[a].keys() & prof[b].keys())
        pa=[prof[a][k][0] for k in overlap]
        pb=[prof[b][k][0] for k in overlap]
        domains[a],domains[b]=join_exact(domains[a],domains[b],source,pa,pb)
        assert [len(domains[a]),len(domains[b])]==[next_a,next_b]
    assert list(map(len,domains))==case["after"]
    for witness in case["witnesses"]:
        keys={}
        for index,start,digest in zip(prof,witness["starts"],witness["text_hashes"],strict=True):
            passage=source[start:start+sum(map(len,index.values()))]
            assert sha(passage.encode())==digest
            for k,indices in index.items():
                for i in indices:
                    assert keys.setdefault(k,passage[i])==passage[i]
        assert sha(json.dumps(sorted(keys.items())).encode())==witness["necessary_map_sha256"]
    return domains


def numeric(frame,chart,mode):
    a,b,d,x=[chart[v] for v in frame]
    if mode=="ratio":
        return (x-a)*INV[(a-b)%83]%83
    if x==d:
        return 83
    f=(x-a)*INV[(x-d)%83]%83
    g=(b-a)*INV[(b-d)%83]%83
    return f*INV[g]%83


def triple_starts(records,domains,source):
    prof=maps(records)
    pairings={}
    for a,b in ((0,1),(0,2),(1,2)):
        k=sorted(prof[a].keys() & prof[b].keys())
        left={x:tuple(source[x+prof[a][q][0]] for q in k) for x in domains[a]}
        right={x:tuple(source[x+prof[b][q][0]] for q in k) for x in domains[b]}
        pairings[a,b]={(x,y) for x,s in left.items() for y,t in right.items() if s==t}
    result=[(x,y,z) for x,y,z in product(*domains[:3]) if (x,y) in pairings[0,1] and
            (x,z) in pairings[0,2] and (y,z) in pairings[1,2]]
    return dict(triples=len(result),shared=sum(x==y==z for x,y,z in result))


def main():
    raw=(HERE/"result.json").read_bytes()
    result=json.loads(raw)
    for file,digest in result["hashes"].items():
        assert sha((ROOT/file).read_bytes())==digest
    corpus=json.loads((ROOT/"data/corpus.json").read_bytes())
    rows=[corpus["full"][n] for n in corpus["names"]]
    assert rows==result["target"] and sum(map(len,rows))==1036
    test={}
    charts=set(chartset())
    rng=random.Random(114255)
    chart_draws=[rng.sample(range(83),83) for _ in range(64)]
    for mode in ("ratio","projective"):
        records,starts=describe(rows,mode,0)
        assert (records,starts)==describe(rows,mode,1)
        occurrence=defaultdict(list)
        for p,(row,start) in enumerate(zip(records,starts,strict=True)):
            for j,(k,f) in enumerate(row,start):
                occurrence[k].append([p,j])
        target=result["inventory"][mode]
        assert target["distinct"]==len(occurrence) and target["starts"]==starts
        assert target["cross_time"]==[[list(k),v] for k,v in sorted(occurrence.items())
                                       if len({t for p,t in v})>1]
        for chart in chart_draws:
            witness={}
            for row in records:
                for key,frame in row:
                    val=numeric(frame,chart,mode)
                    assert witness.setdefault(key,val)==val
        for lang,filename in BOOKS.items():
            for profile in ("letters","spaces"):
                name=f"{mode}-{lang}-{profile}"
                c=result["sources"][name]
                source=read_book(ROOT/filename,profile)
                domains=verify_case(c,records,source)
                if mode=="projective":
                    test[name]=triple_starts(records,domains,source)
        fixture=result["plants"][mode]
        chart=fixture["chart"]
        assert sha(bytes(chart))==fixture["chart_sha256"] and sorted(chart)==list(range(83))
        normalized=tuple((x-chart[0])*INV[(chart[1]-chart[0])%83]%83 for x in chart)
        assert normalized not in charts
        samples=fixture["rows"]
        assert list(map(len,samples))==list(map(len,rows))
        data,_=describe(samples,mode,0)
        actual=[[numeric(frame,chart,mode) for k,frame in row] for row in data]
        truth=fixture["truth"]
        assert actual==truth["codes"]
        assert ["".join(truth["meaning"][x-1] for x in row) for row in actual]==truth["plaintext"]
        en=read_book(ROOT/BOOKS["en"],"spaces")
        assert [en[s:s+len(r)] for s,r in zip(truth["source_starts"],actual,strict=True)]==truth["plaintext"]
        verify_case(fixture["screen"],data,en)
    receipt=dict(status="PASS",result_sha256=sha(raw),audit_sha256=sha(Path(__file__).read_bytes()),
                 arbitrary_chart_checks=128, opening_domains=test)
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print(receipt,flush=True)


if __name__=="__main__":
    main()
