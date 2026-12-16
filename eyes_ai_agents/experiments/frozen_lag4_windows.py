"""Exact private-entry replay for a ciphertext window under a frozen deck key."""
import hashlib
import itertools
import json
from pathlib import Path
from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver
from frozen_lag4_pairs import ROOT,N,generate


def solve(row,key,budget):
    ids=IDPool()
    heads=sorted(set(key['heads'].values()))
    moves={int(h):tuple(sorted(v)) for h,v in key['moves'].items()}
    groups=sorted(set(moves.values()))
    solver=Solver(name='cadical195')
    def atmost(vs):
        for clause in CardEnc.atmost(vs,bound=1,vpool=ids).clauses:solver.add_clause(clause)
    def mux(sel,on,off):
        y=ids.id()
        for signal,value in ((-sel,on),(sel,off)):
            solver.add_clause([signal,-y,value])
            solver.add_clause([signal,y,-value])
        return y
    root=[[ids.id() for _ in range(7)] for i in range(N)]
    # Name only the observed root labels. All remaining slots may be completed freely.
    for c in sorted(set(row)):
        choices=[]
        for bits in root:
            flag=ids.id()
            match=[v if c>>j&1 else -v for j,v in enumerate(bits)]
            for lit in match:solver.add_clause([-flag,lit])
            solver.add_clause([flag]+[-v for v in match])
            choices.append(flag)
        solver.add_clause(choices)
        atmost(choices)
    deck=root[:]
    selectors=[]
    for c in row:
        choices={h:ids.id() for h in heads}
        selectors.append(choices)
        solver.add_clause(list(choices.values()))
        atmost(list(choices.values()))
        for h,v in choices.items():
            for j,x in enumerate(deck[h]):solver.add_clause([-v,x if c>>j&1 else -x])
        # Groups are mutually exclusive. Sequential conditional swaps also handle
        # endpoints shared by two different rules.
        for pair in groups:
            members=[v for h,v in choices.items() if moves.get(h)==pair]
            active=ids.id()
            solver.add_clause([-active]+members)
            for v in members:solver.add_clause([active,-v])
            a,b=pair
            left=deck[a];right=deck[b]
            deck[a]=[mux(active,y,x) for x,y in zip(left,right)]
            deck[b]=[mux(active,x,y) for x,y in zip(left,right)]
        deck=deck[1:]+deck[:1]
    solver.conf_budget(budget)
    result=solver.solve_limited()
    out=dict(status={None:'cap',False:'excluded',True:'replayed'}[result],conflicts=solver.accum_stats()['conflicts'])
    if result:
        true=set(v for v in solver.get_model() if v>0)
        decoded=[next(h for h,v in choices.items() if v in true) for choices in selectors]
        raw=[sum((x in true)<<j for j,x in enumerate(bits)) for bits in root]
        wanted=set(row)
        spare=iter(sorted(set(range(N))-wanted))
        chart=[c if c in wanted else next(spare) for c in raw]
        assert len(set(chart))==N
        deck=chart.copy()
        for c,h in zip(row,decoded):
            assert deck[h]==c
            if h in moves:
                a,b=moves[h];deck[a],deck[b]=deck[b],deck[a]
            deck=deck[1:]+deck[:1]
        out.update(root=chart,heads=decoded)
    solver.delete()
    return out


def windows(rows):
    for n,r in rows.items():
        for i in range(len(r)-4):
            if r[i]==r[i+4]:
                start=max(0,min(i-6,len(r)-17))
                yield n,i,start,r[start:start+17]


if __name__=='__main__':
    source=ROOT/'data/corpus.json'
    prior=Path(__file__).with_name('four_copy_no_doubles.json')
    rows=json.loads(source.read_bytes())['full']
    model=json.loads(prior.read_bytes())['results'][0]
    key=model['key']
    control=generate({n:len(r) for n,r in rows.items()},key,37)
    out={}
    for name,panel in [('control',control),('target',rows)]:
        results=[]
        for n,i,start,row in windows(panel):
            result=solve(row,key,5000)
            results.append(dict(panel=n,anchor=i,start=start,**result))
        print(name,{s:sum(r['status']==s for r in results) for s in ('excluded','cap','replayed')},flush=True)
        out[name]=results
    assert all(r['status']!='excluded' for r in out['control'])
    out.update(coordinates='raw0, 17-cell windows with six flanks when available; anchor is first lag4 endpoint',key_sha256=model['key_sha256'],hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,Path(__file__),Path(__file__).with_name('frozen_lag4_pairs.py'))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
