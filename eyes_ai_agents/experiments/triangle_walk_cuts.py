"""Bounds on the least-used part of any three-way partition of walk positions."""
import hashlib
import json
from pathlib import Path
import random
import sys

from pysat.card import ITotalizer
from pysat.formula import IDPool
from pysat.solvers import Solver

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from eyes import load_corpus,parse_transcription


def cut(rows):
    pool=IDPool()
    labels=sorted({c for r in rows for c in r})
    ge={c:pool.id(('a',c)) for c in labels}
    eq={c:pool.id(('b',c)) for c in labels}
    clauses=[]
    for p,row in enumerate(rows):
        bits=[pool.id((p,i)) for i in range(len(row)+1)]
        for c,a,b in zip(row,bits,bits[1:]):
            x,y=ge[c],eq[c]
            clauses.extend([[-a,x],[-b,x],[a,b,-x],[-y,a],[-y,b],[-a,-b,y]])
    mass=[*ge.values(),*eq.values()]
    cap=len(mass)//3
    # Two upper-bound totalizers express both sides of the interval.
    with ITotalizer(lits=mass,ubound=cap,top_id=pool.top) as pos:
        with ITotalizer(lits=[-x for x in mass],ubound=len(mass)-1,top_id=pos.top_id) as neg:
            with Solver(name='cadical195',bootstrap_with=clauses+pos.cnf.clauses+neg.cnf.clauses) as s:
                lo,hi=0,cap
                witness={}
                while lo<hi:
                    mid=(lo+hi+1)//2
                    s.conf_budget(150000)
                    result=s.solve_limited(assumptions=[-pos.rhs[cap],-neg.rhs[len(mass)-mid]])
                    if result is None:
                        break
                    if not result:
                        hi=mid-1
                        continue
                    model=set(s.get_model())
                    witness={c:int(ge[c] in model)+int(eq[c] in model) for c in labels}
                    lo=sum(witness.values())
                    assert mid<=lo<=cap
                    for row in rows:
                        states={0,1}
                        for c in row:
                            states={witness[c]-a for a in states if witness[c]-a in (0,1)}
                        assert states
    return dict(total=len(mass),cap=cap,bounds=[lo,hi],support={k:v for k,v in witness.items() if v})


def charts(rows,start):
    return [[c+83*(i%2) for i,c in enumerate(row) if i>=start] for row in rows.values()]


def run():
    raw=load_corpus()
    d,coords=parse_transcription()
    assert d==raw
    for points in coords.values():
        assert all((point[0][0]>point[-1][0])==bool(i%2) for i,point in enumerate(points))
    rng=random.Random(1418)
    plants=[]
    for n in (4,7):
        rows=[]; codes=[{},{}];edges={}
        for _ in range(9):
            hidden=rng.choices(range(n),k=116)
            row=[]
            for i,(u,v) in enumerate(zip(hidden,hidden[1:])):
                key=tuple(sorted((u,v)))
                table=codes[i%2]
                c=table.setdefault(key,len(table))+83*(i%2)
                edges[c]=key;row.append(c)
            rows.append(row)
        test=cut(rows)
        attainable=[sum((u in g)+(v in g) for u,v in edges.values()) for mask in range(1<<n)
                    for g in [{i for i in range(n) if mask>>i&1}]]
        assert max(x for x in attainable if x<=test['cap'])<=test['bounds'][1]
        plants.append(test['bounds'])
    cases=[cut(charts(raw,i)) for i in (0,1)]
    path=Path(__file__).with_name('short_lag_resync_audit')/'controls.json'
    controls=[cut(charts(x['full'],0))['bounds'] for x in json.loads(path.read_bytes())[:4]]
    return dict(cases=cases,plants=plants,controls=controls,coords='raw0 incl/excl first; original orientation retained',
                hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (ROOT/'data/corpus.json',path,Path(__file__))})


if __name__=='__main__':
    r=run()
    print(r)
    Path(__file__).with_suffix('.json').write_text(json.dumps(r,indent=2))
