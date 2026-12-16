"""Build chart-free rational identity classes and scan full source offsets."""
import hashlib
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.homophonic_context_source.run import (
    BOOKS, normalize, index, domain, pairs, propagate, independent_starts,
)
from experiments.relative_rank_feedback.run import plant, decode

CORPUS=ROOT/"data/corpus.json"
P=83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def signature(a,b,d,x,mode):
    if x==a:
        return (-1,0)
    if x==b:
        return (-1,1 if mode=="projective" else 82)
    if mode=="ratio":
        return (a,b,x)
    if x==d:
        return (-1,83)
    return min((x,b,a,d),(b,x,d,a),(a,d,x,b),(d,a,b,x))


def symbolic(rows,mode,cut):
    result=[]
    offsets=[]
    for row in rows:
        coded=[]
        for t in range(4,len(row)):
            distinct=list(dict.fromkeys(reversed(row[cut:t])))
            if len(distinct)>=3:
                coded.append(signature(*distinct[:3],row[t],mode))
        result.append(coded)
        offsets.append(len(row)-len(coded))
    return result,offsets


def occurrences(keys,offsets):
    found=defaultdict(list)
    for p,(row,start) in enumerate(zip(keys,offsets,strict=True)):
        for i,code in enumerate(row,start):
            found[code].append((p,i))
    return found


def shared_starts(text,length,found,offset):
    starts=np.arange(len(text)-length+1,dtype=np.int32)
    for times in found.values():
        positions=sorted({t-offset[p] for p,t in times})
        for t in positions[1:]:
            starts=starts[text[starts+t]==text[starts+positions[0]]]
    return starts


def explain(source,keys,starts):
    table={}
    offered=[]
    for row,base in zip(keys,starts,strict=True):
        text=source[base:base+len(row)]
        assert len(row)==len(text)
        offered.append(sha(text.encode()))
        for k,c in zip(row,text,strict=True):
            assert table.setdefault(k,c)==c
    mapping=sorted(table.items())
    return dict(starts=starts,text_hashes=offered,necessary_map_sha256=sha(json.dumps(mapping).encode()))


def screen(source,keys,warm,truth=None):
    letters={c:i for i,c in enumerate(sorted(set(source)))}
    text=np.array([letters[c] for c in source],dtype=np.uint8)
    ahead=occurrences(keys,warm)
    maps,repeats=zip(*(index(r) for r in keys),strict=True)
    domains=[domain(text,len(row),r) for row,r in zip(keys,repeats,strict=True)]
    original=list(map(len,domains))
    joint=shared_starts(text,max(map(len,keys)),ahead,warm)
    count=len(joint)
    if truth:
        assert all(x in d for x,d in zip(truth,domains,strict=True))
        explain(source,keys,truth)
    reductions,nodes=[],0
    if count:
        samples=[[int(x)]*9 for x in joint[:2]]
        status="common-start-compatible"
    else:
        links=pairs(maps)
        reductions=propagate(text,domains,links)
        if all(len(d) for d in domains):
            if truth:
                assert all(x in d for x,d in zip(truth,domains,strict=True))
            samples,nodes,status=independent_starts(text,domains,links)
        else:
            assert truth is None
            samples,status=[],"empty-domain"
    report=dict(status=status,common_count=count,
                common_sha256=sha(joint.astype("<i4").tobytes()),nodes=nodes,
                original=original,after=list(map(len,domains)),reductions=reductions,
                witnesses=[explain(source,keys,x) for x in samples])
    return report


def main():
    data=json.loads(CORPUS.read_bytes())
    rows=[data["full"][n] for n in data["names"]]
    assert sum(map(len,rows))==1036
    tests={}
    inventory={}
    sources={}
    for mode in ("ratio","projective"):
        keys,warm=symbolic(rows,mode,0)
        assert (keys,warm)==symbolic(rows,mode,1)
        found=occurrences(keys,warm)
        inventory[mode]=dict(distinct=len(found),starts=warm,
                             cross_time=[[list(code),values] for code,values in sorted(found.items())
                                         if len({t for p,t in values})>1])
        for lang,path in BOOKS.items():
            for norm in ("letters","spaces"):
                source=normalize(path,norm)
                name=f"{mode}-{lang}-{norm}"
                candidate=screen(source,keys,warm)
                sources[name]=candidate
                print(name,candidate["status"],candidate["common_count"],candidate["after"],flush=True)
    en=normalize(BOOKS["en"],"spaces")
    for j,mode in enumerate(("ratio","projective")):
        rng=random.Random(114200+j)
        chart=rng.sample(range(P),P)
        raw,truth=plant(en,rows,chart,mode,j,219_000+43_000*j,114210+j)
        decoded,start=decode(raw,chart,mode,j)
        assert decoded==truth["codes"]
        keys,warm=symbolic(raw,mode,j)
        assert warm==start
        witness=screen(en,keys,warm,truth["source_starts"])
        assert witness["witnesses"]
        tests[mode]=dict(rows=raw,chart=chart,truth=truth,screen=witness,
                         chart_sha256=sha(bytes(chart)))
        print("plant",mode,witness["status"],witness["common_count"],flush=True)
    input_files=[CORPUS,*BOOKS.values(),Path(__file__),
                 ROOT/"experiments/homophonic_context_source/run.py",
                 ROOT/"experiments/relative_rank_feedback/run.py"]
    result=dict(target=rows,sources=sources,inventory=inventory,plants=tests,
                hashes={str(f.relative_to(ROOT)):sha(f.read_bytes()) for f in input_files})
    (HERE/"result.json").write_text(json.dumps(result,indent=2),encoding="utf-8")


if __name__=="__main__":
    main()
