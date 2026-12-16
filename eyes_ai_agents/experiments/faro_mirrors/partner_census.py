"""Enumerate supported mirror edges by finding witnesses for unseen components."""
from itertools import combinations
import hashlib
import json
from pathlib import Path
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver
from hidden_pairs import CORPUS, HERE, WINDOWS, charts
from one_break import BASE, deck, make_plant


def census(maps,n=82):
    edges=list(combinations(range(n),2))
    parent={e:e for e in edges}
    def root(e):
        while parent[e]!=e:
            parent[e]=parent[parent[e]]
            e=parent[e]
        return e
    links=[]
    for chart in maps:
        m=dict(chart)
        assert len(m)==len(set(chart))==len(set(m.values()))
        for a,b in combinations(sorted(m),2):
            c,d=sorted((m[a],m[b]))
            parent[root((a,b))]=root((c,d))
            links.append(((a,b),(c,d)))
    pool=IDPool()
    variables={e:pool.id(root(e)) for e in edges}
    clauses=[]
    for v in range(n):
        ids=[i for e,i in variables.items() if v in e]
        unique=set(ids)
        clauses.extend([[-i] for i in unique if ids.count(i)>1])
        clauses.extend(CardEnc.equals(lits=sorted(unique),bound=1,vpool=pool,
                                      encoding=EncType.seqcounter).clauses)
    unseen=set(variables.values())
    models=0
    with Solver(name='cadical195',bootstrap_with=clauses) as s:
        while unseen and s.solve():
            chosen=set(s.get_model())
            yes={e for e,v in variables.items() if v in chosen}
            assert sorted(i for e in yes for i in e)==list(range(n))
            assert all((e in yes)==(f in yes) for e,f in links)
            new=unseen&chosen
            assert new
            unseen-=new
            models+=1
            if unseen:
                s.add_clause(sorted(unseen))
    allowed={e for e,v in variables.items() if v not in unseen}
    return allowed,models


def main():
    from itertools import permutations
    from random import Random
    rng=Random(1363003)
    for _ in range(30):
        n=8
        maps=[]
        for _ in range(3):
            k=rng.randrange(2,n)
            maps.append(list(zip(rng.sample(range(n),k),rng.sample(range(n),k))))
        allowed,_=census(maps,n)
        all_possible=set()
        def enumerate_pairs(free,pairs):
            if not free:
                if all(all(((a,b) in pairs)==(tuple(sorted((m[a],m[b]))) in pairs)
                    for a,b in combinations(sorted(m),2)) for m in map(dict,maps)):
                    all_possible.update(pairs)
                return
            a=min(free)
            for b in free-{a}:
                enumerate_pairs(free-{a,b},pairs|{(a,b)})
        enumerate_pairs(set(range(n)),set())
        assert allowed==all_possible
    data=json.loads(CORPUS.read_bytes())
    raw=[data['full'][n] for n in data['names']]
    records=[]
    for skip in (0,1):
        plant=make_plant(raw,skip,False)
        for name,rows in [('eyes',[r[skip:] for r in raw]),('plant',plant)]:
            top=deck(BASE+179)[0] if name=='plant' else min(set(range(83))-{r[0] for r in rows})
            maps=charts(rows,skip,top)
            all_edges,models=census(maps)
            choices=[sum(v in e for e in all_edges) for v in range(82)]
            if name=='plant':
                p=deck(BASE+179)[1:]
                names=[x for x in range(83) if x!=top]
                assert all(tuple(sorted((names.index(p[i]),names.index(p[81-i])))) in all_edges for i in range(41))
            fold=[]
            for j in range(4):
                train,_=census(maps[:j]+maps[j+1:])
                assert train>=all_edges
                fold.append(len(train)-len(all_edges))
            records.append(dict(name=name,skip=skip,top=top,allowed=len(all_edges),forbidden=3321-len(all_edges),
                choices=choices,extra_forbidden_per_heldout=fold,models=models,
                allowed_sha256=hashlib.sha256(json.dumps(sorted(all_edges)).encode()).hexdigest()))
            print(name,skip,top,len(all_edges),min(choices),max(choices),fold,flush=True)
    files=[CORPUS,Path(__file__),HERE/'hidden_pairs.py',HERE/'one_break.py']
    (HERE/'partner_census.json').write_text(json.dumps(dict(records=records,windows=WINDOWS,
        coordinates='canonical lower slots in ascending card order excluding initial top; zero-based raw windows',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=2)+'\n')


if __name__=='__main__':
    main()
