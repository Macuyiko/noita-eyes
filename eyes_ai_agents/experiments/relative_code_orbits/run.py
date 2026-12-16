"""Exact projective orbit and frame-code consistency for fixed source witnesses."""
import hashlib
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations, permutations
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Cadical195


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.relative_rank_feedback.audit import BOOKS, read_book
from experiments.chart_free_relative_source.audit import describe

CORPUS=ROOT/"data/corpus.json"
PRIOR=ROOT/"experiments/chart_free_relative_source/result.json"
P=83
CODES=range(2,83)
BUDGET=300_000


def sha(data):
    return hashlib.sha256(data).hexdigest()


def determinant(a,b):
    return (1 if b!=P else 0) if a==P else -1 if b==P else a-b


def cross(p):
    x,b,a,d=p
    up=determinant(x,a)*determinant(b,d)
    down=determinant(x,d)*determinant(b,a)
    return P if down%P==0 else up*pow(down%P,-1,P)%P


def transforms():
    table={}
    for keys in permutations(range(4)):
        vals={}
        for v in CODES:
            base=(v,1,0,P)
            vals[v]=cross([base[k] for k in keys])
        assert set(vals.values())==set(CODES)
        table[keys]=vals
    return table


TRANSFORM=transforms()


def permutation(canonical,ordered):
    return tuple(canonical.index(x) for x in ordered)


def requests(rows,plaintext,mode):
    records,offset=describe(rows,mode,0)
    assert (records,offset)==describe(rows,mode,1)
    needs=defaultdict(set)
    frames=defaultdict(set)
    special={}
    for row,text in zip(records,plaintext,strict=True):
        assert len(row)==len(text)
        for (_,pt),letter in zip(row,text,strict=True):
            a,b,d,x=pt
            if mode=="ratio":
                d=P
            if x in (a,b,d):
                code=0 if x==a else 1 if x==b else P
                assert special.setdefault(code,letter)==letter
                continue
            geometry=tuple(sorted((x,b,a,d)))
            shape=permutation(geometry,(x,b,a,d))
            needs[geometry].add((shape,letter))
            x0,x1,x2=sorted((a,b,d))
            frame=permutation(geometry,(x,x1,x0,x2))
            frames[(x0,x1,x2)].add((geometry,frame))
    return needs,frames,special


def build(needs,frames,alphabet):
    active={g for g,n in needs.items() if len(n)>1}
    frame_links=[]
    for entries in frames.values():
        for (a,fa),(b,fb) in combinations(sorted(entries),2):
            assert a!=b
            active.update((a,b))
            frame_links.append((a,fa,b,fb))
    pool=IDPool()
    table={(x,l):pool.id(("letter",x,l)) for x in CODES for l in alphabet}
    values={(g,x):pool.id(("value",g,x)) for g in sorted(active) for x in CODES}
    clauses=[]
    for x in CODES:
        xs=[table[x,l] for l in alphabet]
        clauses.extend(CardEnc.equals(xs,1,vpool=pool,encoding=EncType.seqcounter).clauses)
    for geom in sorted(active):
        xs=[values[geom,x] for x in CODES]
        clauses.extend(CardEnc.equals(xs,1,vpool=pool,encoding=EncType.seqcounter).clauses)
        for orientation,l in sorted(needs[geom]):
            clauses.extend([-v,table[TRANSFORM[orientation][x],l]] for x,v in zip(CODES,xs,strict=True))
    for a,fa,b,fb in frame_links:
        inv={n:x for x,n in TRANSFORM[fb].items()}
        clauses.extend([-values[a,x],-values[b,inv[z]]] for x,z in TRANSFORM[fa].items())
    inactive={next(iter(c))[1] for g,c in needs.items() if g not in active}
    for letter in sorted(inactive):
        clauses.append([table[x,letter] for x in CODES])
    return active,table,values,clauses,len(frame_links),pool.top


def literal(needed,table,assigned):
    for g,item in needed.items():
        if g not in assigned:
            (t,c),=item
            assigned[g]=next(x for x in CODES if table[TRANSFORM[t][x]]==c)
        assert all(table[TRANSFORM[t][assigned[g]]]==c for t,c in item)


def solve(task):
    name,rows,mode,plain,alphabet,truth,starts=task
    needs,frames,special=requests(rows,plain,mode)
    active,table,values,clauses,nlinks,top=build(needs,frames,alphabet)
    pinned=None
    if truth:
        chart,meaning=truth["chart"],truth["truth"]["meaning"]
        pins=[values[g,cross([chart[x] if x<P else P for x in g])] for g in active]
        pins+=[table[x,meaning[(x if mode=="projective" else P-x)-1]] for x in CODES]
        with Cadical195(bootstrap_with=clauses) as solver:
            pinned=solver.solve(assumptions=pins)
            assert pinned
    with Cadical195(bootstrap_with=clauses,with_proof=True) as solver:
        solver.conf_budget(BUDGET)
        verdict=solver.solve_limited()
        answer=dict(status={True:"SAT",False:"UNSAT",None:"UNKNOWN"}[verdict],stats=solver.accum_stats(),
                    active_groups=len(active),groups=len(needs),links=nlinks,vars=top,clauses=len(clauses),
                    pinned=pinned,starts=starts,anchor_meanings=special)
        if verdict is True:
            model=set(solver.get_model())
            chosen={g:x for (g,x),v in values.items() if v in model}
            key={x:l for (x,l),v in table.items() if v in model}
            literal(needs,key,chosen)
            answer["key"]=key
            answer["canonical"]=[[list(g),x] for g,x in sorted(chosen.items())]
            for previous,item in frames.items():
                assert len({TRANSFORM[t][chosen[g]] for g,t in item})==len(item)
        if verdict is False:
            proof=solver.get_proof()
            if proof:
                (HERE/f"{name}.drat").write_bytes(("\n".join(proof)+"\n").encode())
                body="".join(" ".join(map(str,c))+" 0\n" for c in clauses)
                (HERE/f"{name}.cnf").write_bytes((f"p cnf {top} {len(clauses)}\n"+body).encode())
    print(name,answer["status"],answer["active_groups"],answer["stats"]["conflicts"],flush=True)
    return name,answer


def main():
    original=json.loads(CORPUS.read_bytes())
    rows=[original["full"][name] for name in original["names"]]
    assert sum(map(len,rows))==1036
    earlier=json.loads(PRIOR.read_bytes())
    assert earlier["target"]==rows
    tasks=[]
    en=read_book(ROOT/BOOKS["en"],"spaces")
    for mode,case in earlier["plants"].items():
        truth=case["truth"]
        tasks.append((f"plant-{mode}",case["rows"],mode,truth["plaintext"],
                      sorted(set(en)),case,truth["source_starts"]))
    with ProcessPoolExecutor(max_workers=6) as executor:
        results=dict(executor.map(solve,tasks))
        gate=all(x["pinned"] and x["status"]=="SAT" for x in results.values())
        if gate:
            targets=[]
            for name,fixture in earlier["sources"].items():
                mode,lang,norm=name.split("-")
                text=read_book(ROOT/BOOKS[lang],norm)
                for i,version in enumerate(fixture["witnesses"]):
                    offsets=version["starts"]
                    plaintext=[text[s:s+len(row)-4] for s,row in zip(offsets,rows,strict=True)]
                    targets.append((f"{name}-{i}",rows,mode,plaintext,sorted(set(text)),None,offsets))
            results.update(executor.map(solve,targets))
    source=(CORPUS,PRIOR,Path(__file__),*(ROOT/b for b in BOOKS.values()),
            ROOT/"experiments/chart_free_relative_source/audit.py",
            ROOT/"experiments/relative_rank_feedback/audit.py")
    output=dict(gate=gate,results=results,transform_sha256=sha(bytes(
        v for x in sorted(TRANSFORM) for v in TRANSFORM[x].values())),
        hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in source})
    (HERE/"result.json").write_text(json.dumps(output,indent=2),encoding="utf-8")


if __name__=="__main__":
    main()
