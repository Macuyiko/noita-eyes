"""Learn clauses over transposed card labels from inconsistent clock-slot equations."""
import hashlib
import itertools
import json
import random
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver
from four_copy_two_edits import ROOT, layout, plant


def attempt(rows,pair,limit):
    panels=layout(pair)
    pool=IDPool()
    bits={}
    solver=Solver(name='cadical195')
    cuts={}
    for n,cells in panels.items():
        cuts[n]=[(t,h) for t,h in cells.items() if 100<=h<108]
        for t,h in cuts[n]:
            vs=[pool.id((h,c)) for c in range(83)]
            bits[h]=vs
            for clause in CardEnc.atmost(vs,bound=2,vpool=pool).clauses:
                solver.add_clause(clause)
            for v in vs:
                solver.add_clause([-v]+[w for w in vs if w!=v])
    def trace(n,t,u,c,swaps):
        proof=set()
        steps=cuts[n] if t<u else reversed(cuts[n])
        for at,h in steps:
            if min(t,u)<=at<max(t,u):
                a=swaps[h]
                if c in a:
                    proof.update(-bits[h][x] for x in a)
                    c=a[1-a.index(c)]
                else:proof.add(bits[h][c])
        return c,proof
    def reason(n,t,u,swaps):
        f=trace(n,t,u,rows[n][t],swaps)[1]
        r=trace(n,u,t,rows[n][u],swaps)[1]
        return min((f,r),key=len)
    def analyze(swaps):
        parent={}
        graph=defaultdict(list)
        observations=[]
        eqs=[]
        def root(x):
            if x not in parent:return x,0
            y,d=parent[x]
            a,b=root(y)
            parent[x]=a,(b+d)%83
            return parent[x]
        def path(g,h):
            stack=[(g,set(),None)]
            while stack:
                x,rs,prev=stack.pop()
                if x==h:return rs
                for y,e in graph[x]:
                    if y!=prev:stack.append((y,rs|e,x))
            raise AssertionError
        for n,cells in panels.items():
            first=min(cells)
            prev={}
            for t,h in cells.items():
                label=trace(n,t,first,rows[n][t],swaps)[0]
                observations.append((n,t,h,label))
                if label in prev:
                    u,g=prev[label]
                    eqs.append((reason(n,t,u,swaps),n,u,t,g,h))
                prev[label]=t,h
        eqs.sort(key=lambda e:len(e[0]))
        clauses=[]
        for why,n,u,t,g,h in eqs:
            a,i=root(g)
            b,j=root(h)
            if a==b:
                if (j-i+t-u)%83:clauses.append(path(g,h)|why)
            else:
                parent[b]=(a,(i+u-t-j)%83)
                graph[g].append((h,why))
                graph[h].append((g,why))
        occupied={}
        groups=defaultdict(list)
        for n,t,h,label in observations:
            a,i=root(h)
            index=n,a,(i+t)%83
            if index in occupied:
                u,g,other=occupied[index]
                if other!=label:clauses.append(path(g,h)|reason(n,t,u,swaps))
            occupied[index]=t,h,label
            groups[a].append((n,t,h,i,label))
        types={h for n,t,h,label in observations}
        for h,swap in swaps.items():
            if not swap:continue
            for g in types:
                if swaps.get(g) or root(h)!=root(g):continue
                # A nonidentity transition cannot share a head with an identity one.
                why={-bits[h][swap[0]]}
                if g in bits:why.update(bits[g])
                clauses.append(why|path(h,g))
        if clauses:return clauses,None
        # Choose component shifts, then constrain chart slots and fill missing cards.
        order=sorted(groups,key=lambda a:-len(groups[a]))
        rng=random.Random(37)
        import z3
        solver=z3.Solver()
        solver.set(timeout=750)
        def var(name):
            x=z3.Int(name)
            solver.add(x>=0,x<83)
            return x
        def plus(x,d):
            d=d%83
            if d==0:return x
            return z3.If(x>=83-d,x+d-83,x+d)
        gauges={a:var(f'g{a}') for a in order}
        solver.add(gauges[order[0]]==0)
        heads={h:plus(gauges[root(h)[0]],root(h)[1]) for h in types}
        slots={n:{} for n in panels}
        for n,t,h,label in observations:
            a,i=root(h)
            slots[n][label]=plus(gauges[a],i+t-min(panels[n]))
        moves={}
        for n,ds in panels.items():
            first=min(ds)
            for t,h in cuts[n]:
                if not swaps[h]:continue
                endpoints=[]
                for c in swaps[h]:
                    label=trace(n,t,first,c,swaps)[0]
                    if label not in slots[n]:slots[n][label]=var(f'{n}s{label}')
                    endpoints.append(plus(slots[n][label],first-t))
                moves[h]=endpoints
            solver.add(z3.Distinct(list(slots[n].values())))
        for h,(a,b) in moves.items():
            for g in types:
                if h==g:continue
                if g in moves:
                    c,d=moves[g]
                    same=z3.Or(z3.And(a==c,b==d),z3.And(a==d,b==c))
                    solver.add(z3.Implies(heads[h]==heads[g],same))
                else:solver.add(heads[h]!=heads[g])
        if solver.check()==z3.sat:
            m=solver.model()
            val=lambda e:m.eval(e).as_long()
            hs={h:val(x) for h,x in heads.items()}
            keymoves={hs[h]:[val(x) for x in move] for h,move in moves.items()}
            roots={}
            for n,ds in panels.items():
                chart={val(x):c for c,x in slots[n].items()}
                spare=iter(sorted(set(range(83))-set(chart.values())))
                deck=[chart[i] if i in chart else next(spare) for i in range(83)]
                roots[n]=deck.copy()
                for t,h in ds.items():
                    assert deck[hs[h]]==rows[n][t]
                    if hs[h] in keymoves:
                        x,y=keymoves[hs[h]]
                        deck[x],deck[y]=deck[y],deck[x]
                    deck=deck[1:]+deck[:1]
            return [],dict(roots=roots,moves=keymoves,heads=hs)
        return [],None
    learned=0
    skipped=0
    for it in range(limit):
        if not solver.solve():
            solver.delete()
            return dict(status='unresolved' if skipped else 'excluded',models=it,clauses=learned,skipped=skipped)
        positive={v for v in solver.get_model() if v>0}
        swaps={h:[c for c,v in enumerate(vs) if v in positive] for h,vs in bits.items()}
        clauses,key=analyze(swaps)
        if not key and not clauses:
            # Packing can fail heuristically. Skip only this exact label choice.
            skipped+=1
            clause=[]
            for h,vs in bits.items():
                clause.extend([-vs[c] for c in swaps[h]] if swaps[h] else vs)
            solver.add_clause(clause)
            continue
        if key:
            solver.delete()
            out=dict(status='replayed' if key else 'gauge search unresolved',models=it+1,clauses=learned)
            if key:out.update(key=key,key_sha256=hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest())
            return out
        for cl in set(tuple(sorted(x)) for x in clauses):
            solver.add_clause(list(cl))
            learned+=1
    solver.delete()
    return dict(status='cap',models=limit,clauses=learned)


def job(args):
    n,rows,p,limit=args
    return n,attempt(rows,p,limit)


if __name__=='__main__':
    source=ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    pairs=list(itertools.product((2,3),(8,9)))
    tasks=[(str(p)+suffix,rows if not suffix else plant(p,37),p,400) for suffix in (' control','') for p in pairs]
    out={}
    with ProcessPoolExecutor(max_workers=8) as executor:
        for name,result in executor.map(job,tasks):
            out[name]=result
            print(name,{k:v for k,v in result.items() if k not in ('key','key_sha256')},flush=True)
    assert all(v['status']!='excluded' for k,v in out.items() if k.endswith('control'))
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__),Path(__file__).with_name('four_copy_two_edits.py'))}
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,sha256=hashes,coordinates='raw W1 50/80 E2 55/90, [-18,16), E2 gap ordinary')))
