"""Recover or reject affine-equivariant relative-coordinate decoders."""
import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.alternating_rank_atlas.run import atlas
from experiments.homophonic_context_source.run import BOOKS, normalize, index, pairs
from experiments.homophonic_context_source.run import propagate, same_starts, independent_starts

CORPUS=ROOT/"data/corpus.json"
CONTROLS=ROOT/"experiments/short_lag_resync_audit/controls.json"
Q=83
MODES=("ratio","projective")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def coordinate(history,x,mode):
    a,b,d=history
    if mode=="ratio":
        return ((x-a)*pow((a-b)%Q,-1,Q))%Q
    if x==d:
        return Q
    return ((x-a)*(b-d)*pow(((x-d)*(b-a))%Q,-1,Q))%Q


def history_push(history,x):
    if x in history:
        history.remove(x)
    history.insert(0,x)
    del history[3:]


def decode(rows,chart,mode,cut):
    codes=[]
    starts=[]
    for row in rows:
        last=[]
        series=[]
        for t in range(cut,len(row)):
            x=chart[row[t]]
            if t>=4 and len(last)==3:
                if not series:
                    starts.append(t)
                series.append(coordinate(last,x,mode))
            history_push(last,x)
        assert series
        codes.append(series)
    return codes,starts


def plant(ref,rows,chart,mode,cut,offset,seed):
    rng=random.Random(seed)
    alphabet=sorted(set(ref))
    maximum=82 if mode=="ratio" else 83
    names=alphabet*2+[rng.choice(alphabet) for _ in range(maximum-2*len(alphabet))]
    assert len(names)==maximum
    rng.shuffle(names)
    raw,expected,plain,starts=[],[],[],[]
    for row in rows:
        n=len(row)
        prefix=rng.sample(range(Q),4)
        text=ref[offset:offset+n-4]
        starts.append(offset)
        offset+=len(text)
        assert len(text)==n-4
        plain.append(text)
        history=[chart[x] for x in prefix[cut:][::-1][:3]]
        out=prefix.copy()
        codes=[]
        for c in text:
            choices=[]
            for rank,x in enumerate(chart):
                code=coordinate(history,x,mode)
                if code and names[code-1]==c:
                    choices.append((rank,code))
            rank,code=rng.choice(choices)
            out.append(rank)
            history_push(history,chart[rank])
            codes.append(code)
        raw.append(out)
        expected.append(codes)
    return raw,dict(meaning=names,plaintext=plain,codes=expected,source_starts=starts,seed=seed)


def transfer(rows,codes,starts,cut):
    seen=set()
    blocks=[Counter(),Counter()]
    for p,(row,code,start) in enumerate(zip(rows,codes,starts,strict=True)):
        for i,(a,b) in enumerate(zip(code,code[1:]),start+1):
            if i<=30 or a==b:
                continue
            prefix=bytes(row[cut:i+1])
            if prefix not in seen:
                blocks[p>=7][a,b]+=1
            seen.add(prefix)
    train,reserve=blocks
    return sum(n*(n-1)//2 for n in train.values()),sum(train[x]*n for x,n in reserve.items())


def variants(rows,charts):
    return [(i,m,c,*decode(rows,q,m,c)) for i,q in enumerate(charts)
            for m in MODES for c in (0,1)]


def ranking(rows,options):
    entries=[]
    for i,m,c,code,start in options:
        s,v=transfer(rows,code,start,c)
        entries.append(dict(key=[i,m,c],score=s,transfer=v))
    ordered=sorted(entries,key=lambda d:(-d["score"],d["key"]))
    return dict(finalists=ordered[:16],top_ties=sum(x["score"]==ordered[0]["score"] for x in ordered))


@njit
def offsets(text,n,repeats):
    ok=np.empty(len(text)-n+1,dtype=np.int32)
    cursor=0
    for i in range(len(ok)):
        for a,b in repeats:
            if text[i+a]!=text[i+b]:
                break
        else:
            ok[cursor]=i
            cursor+=1
    return ok[:cursor]


def source_scan(options,text):
    alphabet={c:i for i,c in enumerate(sorted(set(text)))}
    letters=np.array([alphabet[c] for c in text],dtype=np.uint8)
    most=max(len(r) for _,_,_,panels,_ in options for r in panels)
    probability={d:int(np.count_nonzero(letters[d:]==letters[:-d])) for d in range(1,most)}
    checks=[]
    for i,m,c,codes,starts in options:
        indexes,repeat=zip(*(index(panel) for panel in codes),strict=True)
        order=sorted(range(9),key=lambda x:(-len(repeat[x]),x))
        local=[]
        domains=[None]*9
        for panel in order:
            repeats=sorted(repeat[panel],key=lambda a:probability[a[1]-a[0]])
            values=offsets(letters,len(codes[panel]),np.array(repeats,dtype=np.int64).reshape(-1,2))
            domains[panel]=values
            local.append([panel,len(values)])
            if not len(values):
                break
        stats=dict(key=[i,m,c],local=local)
        if len(local)==9 and all(n for p,n in local):
            edges=pairs(indexes)
            log=propagate(letters,domains,edges)
            same=same_starts(letters,domains,edges)
            if len(same):
                witness=[[int(x)]*9 for x in same[:2]]
                status="same-start"
            elif all(len(x) for x in domains):
                witness,_,status=independent_starts(letters,domains,edges)
            else:
                witness=[]
                status="empty-domain"
            stats.update(after=list(map(len,domains)),join=log,status=status,solutions=witness)
        checks.append(stats)
    return checks


def main():
    data=json.loads(CORPUS.read_bytes())
    rows=[data["full"][n] for n in data["names"]]
    assert sum(map(len,rows))==1036
    charts,_=atlas()
    assert len(charts)==443
    test=normalize(BOOKS["en"],"spaces")
    summary={}
    for j,(key,at) in enumerate((([17,"ratio",0],193000),([123,"projective",1],292000))):
        i,m,c=key
        raw,truth=plant(test,rows,charts[i],m,c,at,114100+j)
        options=variants(raw,charts)
        score=ranking(raw,options)
        original=next(o for o in options if list(o[:3])==key)
        assert original[3]==truth["codes"]
        truth["chart_sha256"]=sha(bytes(charts[i]))
        matched=source_scan([original],test)[0]
        assert truth["source_starts"] in matched["solutions"]
        fixture=dict(rows=raw,ranking=score,truth=truth,key=key,source=matched)
        summary[f"plant-{j}"]=fixture
        print("plant",j,key,score["finalists"][0],score["top_ties"],matched["status"],flush=True)
    gate=all(case["ranking"]["finalists"][0]["key"]==case["key"] and case["ranking"]["top_ties"]==1
             for case in summary.values())
    eye=variants(rows,charts)
    sources={}
    for lang,path in BOOKS.items():
        for norm in ("letters","spaces"):
            source=normalize(path,norm)
            scanned=source_scan(eye,source)
            sources[f"{lang}-{norm}"]=scanned
            print(lang,norm,Counter(len(x["local"]) for x in scanned),
                  Counter(x.get("status","local reject") for x in scanned),flush=True)
    if gate:
        summary["eyes"]=ranking(rows,eye)
        for c in json.loads(CONTROLS.read_bytes())[:4]:
            r=[c["full"][n] for n in data["names"]]
            summary[f"control-{c['seed']}"]=ranking(r,variants(r,charts))
        for name in ("eyes",*(n for n in summary if n.startswith("control"))):
            print(name,summary[name]["finalists"][0],flush=True)
    files=[CORPUS,CONTROLS,*BOOKS.values(),Path(__file__),
           ROOT/"experiments/homophonic_context_source/run.py",
           ROOT/"experiments/alternating_rank_atlas/run.py"]
    result=dict(gate=gate,cases=summary,sources=sources,num_charts=len(charts),target=rows,
                charts_sha256=sha(bytes(x for q in charts for x in q)),
                hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in files})
    (HERE/"result.json").write_text(json.dumps(result,indent=2),encoding="utf-8")


if __name__=="__main__":
    main()
