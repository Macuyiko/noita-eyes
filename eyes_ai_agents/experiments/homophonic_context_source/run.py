"""Exact whole-panel source joins for homophonic visible-context decoders."""
import hashlib
import json
import random
import re
import unicodedata
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CORPUS=ROOT/"data/corpus.json"
BOOKS={"en":ROOT/"experiments/english_grimm_source/raw_2591.txt",
       "fi":ROOT/"experiments/lumikki_rank_source/raw_collection.txt"}
CAP=200_000
Q=83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def normalize(path,mode):
    text=path.read_text(encoding="utf-8-sig")
    text=re.split(r"(?m)^\*\*\* (?:START|END) OF THE PROJECT GUTENBERG EBOOK.*$",text)
    assert len(text)==3
    text=unicodedata.normalize("NFC",text[1].casefold())
    if mode=="letters":
        return "".join(c for c in text if c.isalpha())
    return " ".join("".join(c if c.isalpha() else " " for c in text).split())


def contexts(rows,m):
    return [[bytes(row[t-m:t+1]) for t in range(m+1,len(row))] for row in rows]


def index(keys):
    first={}
    repeated=[]
    for i,k in enumerate(keys):
        if k in first:
            repeated.append((first[k],i))
        else:
            first[k]=i
    return first,repeated


def domain(text,size,repeated):
    starts=np.arange(len(text)-size+1,dtype=np.int32)
    for a,b in repeated:
        starts=starts[text[starts+a]==text[starts+b]]
    return starts


def project(text,starts,positions):
    vals=np.ascontiguousarray(text[starts[:,None]+np.array(positions,dtype=np.int32)])
    return vals.view(f"V{vals.shape[1]}").ravel()


def pairs(indexes):
    result=[]
    for a,b in combinations(range(len(indexes)),2):
        keys=sorted(indexes[a].keys() & indexes[b].keys())
        if keys:
            result.append((a,b,[indexes[a][k] for k in keys],[indexes[b][k] for k in keys]))
    return sorted(result,key=lambda x:(-len(x[2]),x[:2]))


def propagate(text,domains,links):
    log=[]
    changed=True
    while changed and all(len(x) for x in domains):
        changed=False
        for a,b,pos_a,pos_b in links:
            x,y=domains[a],domains[b]
            key_x=project(text,x,pos_a)
            key_y=project(text,y,pos_b)
            common=np.intersect1d(key_x,key_y)
            domains[a]=x[np.isin(key_x,common)]
            domains[b]=y[np.isin(key_y,common)]
            if len(domains[a])!=len(x) or len(domains[b])!=len(y):
                changed=True
                log.append([a,b,len(x),len(y),len(domains[a]),len(domains[b])])
            if not(len(domains[a]) and len(domains[b])):
                break
    return log


def same_starts(text,domains,links):
    common=domains[0]
    for other in domains[1:]:
        common=np.intersect1d(common,other,assume_unique=True)
    for a,b,pos_a,pos_b in links:
        if not len(common):
            break
        common=common[project(text,common,pos_a)==project(text,common,pos_b)]
    return common


def independent_starts(text, domains, links):
    adjacency=defaultdict(dict)
    for a,b,pa,pb in links:
        adjacency[a][b]=(pa,pb)
        adjacency[b][a]=(pb,pa)
    nodes=0
    solutions=[]
    chosen={}

    def search(pending):
        nonlocal nodes
        if not pending:
            solutions.append([chosen[i] for i in range(len(domains))])
            return len(solutions)>=2
        i=min(pending,key=lambda p:len(pending[p]))
        for value in pending[i]:
            nodes+=1
            if nodes>CAP:
                raise TimeoutError
            rest={}
            for j,starts in pending.items():
                if j==i:
                    continue
                if j in adjacency[i]:
                    left,right=adjacency[i][j]
                    for a,b in zip(left,right,strict=True):
                        starts=starts[text[value+a]==text[starts+b]]
                        if not len(starts):
                            break
                if not len(starts):
                    break
                rest[j]=starts
            else:
                chosen[i]=int(value)
                if search(rest):
                    return True
                del chosen[i]
        return False

    try:
        truncated=search(dict(enumerate(domains)))
    except TimeoutError:
        return solutions,nodes,"capped"
    return solutions,nodes,"two-found" if truncated else "exhausted"


def pack_table(keys,text,starts,alphabet):
    tables=defaultdict(dict)
    for panel,start in zip(keys,starts,strict=True):
        for i,path in enumerate(panel):
            char=text[start+i]
            found=tables[path[:-1]].setdefault(path[-1],char)
            assert char==found and path[-2]!=path[-1]
    for p,mapping in tables.items():
        free=[j for j in range(Q) if j not in mapping and j!=p[-1]]
        missing=sorted(set(alphabet)-set(mapping.values()))
        assert len(free)>=len(missing)
        mapping.update(zip(free,missing))
    return [[list(p),sorted(t.items())] for p,t in sorted(tables.items())]


def scan(rows,m,ref,truth=None):
    alphabet=sorted(set(ref))
    lookup={c:i for i,c in enumerate(alphabet)}
    assert len(alphabet)<Q
    text=np.array([lookup[c] for c in ref],dtype=np.uint8)
    keys=contexts(rows,m)
    table_sizes=defaultdict(set)
    for panel in keys:
        for k in panel:
            table_sizes[k[:-1]].add(k[-1])
    assert max(map(len,table_sizes.values()))+len(alphabet)<=Q-1
    maps,repeats=zip(*(index(panel) for panel in keys),strict=True)
    domains=[domain(text,len(panel),r) for panel,r in zip(keys,repeats,strict=True)]
    original=list(map(len,domains))
    links=pairs(maps)
    reductions=propagate(text,domains,links)
    if truth is not None:
        assert all(x in d for x,d in zip(truth,domains,strict=True))
    common=same_starts(text,domains,links)
    nodes=0
    if len(common):
        solutions=[[int(x)]*len(rows) for x in common[:2]]
        status="same-start-compatible"
    elif all(len(x) for x in domains):
        solutions,nodes,status=independent_starts(text,domains,links)
    else:
        solutions=[]
        status="empty-domain"
    if truth is not None:
        assert solutions
        pack_table(keys,ref,truth,alphabet)
    witnesses=[]
    for starts in solutions:
        table=pack_table(keys,ref,starts,alphabet)
        witnesses.append(dict(starts=starts,key=table,
            key_sha256=sha(json.dumps(table,separators=(",",":")).encode())))
    return dict(memory=m,original=original,after=list(map(len,domains)),reductions=reductions,
                repeats=[len(r) for r in repeats],same_start_count=len(common),
                same_start_sha256=sha(common.astype("<i4").tobytes()),status=status,
                nodes=nodes,witnesses=witnesses)


def plant(ref,lengths,m,seed):
    alphabet=sorted(set(ref))
    assert len(alphabet)*2<=Q
    distinct=[17_000,17_000,17_000,52_000,63_000,74_000,92_000,92_000,92_000]
    rows=[]
    carry={}
    for p,(at,n) in enumerate(zip(distinct,lengths,strict=True)):
        rng=random.Random(seed+p*97)
        raw=rng.sample(range(Q),m+1)
        for c in ref[at:at+n-m-1]:
            ctx=tuple(raw[-m:])
            if ctx not in carry:
                table=alphabet*2+random.Random(seed).choices(alphabet,k=Q-2*len(alphabet))
                random.Random(seed+1+sum(x*Q**i for i,x in enumerate(ctx))).shuffle(table)
                carry[ctx]=table
            x=rng.choice([i for i,t in enumerate(carry[ctx]) if t==c and i!=raw[-1]])
            raw.append(x)
        rows.append(raw)
    return rows,distinct


def main():
    obj=json.loads(CORPUS.read_bytes())
    rows=[obj["full"][x] for x in obj["names"]]
    lengths=list(map(len,rows))
    assert lengths==[99,103,118,102,137,124,119,120,114]
    records={}
    for m in (1,2):
        ref=normalize(BOOKS["en"],"spaces")
        r,truth=plant(ref,lengths,m,114000+m)
        out=scan(r,m,ref,truth)
        records[f"plant-{m}"]=dict(rows=r,truth=truth,seed=114000+m,**out)
        print("plant",m,out["status"],out["after"],flush=True)
    for book,path in BOOKS.items():
        for mode in ("letters","spaces"):
            ref=normalize(path,mode)
            for m in range(1,5):
                out=scan(rows,m,ref)
                records[f"{book}-{mode}-{m}"]=out
                print(book,mode,m,out["original"],out["after"],out["same_start_count"],out["status"],flush=True)
    result=dict(rows=rows,names=obj["names"],cases=records,
                hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in (CORPUS,*BOOKS.values(),Path(__file__))})
    (HERE/"result.json").write_text(json.dumps(result,indent=2),encoding="utf-8")


if __name__=="__main__":
    main()
