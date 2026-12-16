"""Two editable columns in four retrospective excerpts: modular support and exact replay."""
import itertools
import json
import hashlib
import random
from collections import Counter
from pathlib import Path
from four_copy_ordinary_orbits import ANCHORS, ROOT
from four_copy_swap_support import conflict


def layout(edited):
    panels={'W1':{},'E2':{}}
    for i,(name,anchor) in enumerate(ANCHORS):
        for z in range(-18,16):
            panels[name].setdefault(anchor+z,[]).append((i,z))
    panels['E2'][71]=[]
    out={}
    for name,cells in panels.items():
        out[name]={}
        for t,uses in sorted(cells.items()):
            ordinary=[z-30 if z>=12 else z for i,z in uses if z not in edited]
            if ordinary:
                assert len(set(ordinary))==1
                head=ordinary[0]
            elif uses:
                i,z=uses[0]
                head=100+2*i+edited.index(z)
            else:head=200
            out[name][t]=head
    return out


def screen(rows,edited,budget):
    edges=[]
    for panel,cells in layout(edited).items():
        cuts=[(t,h) for t,h in cells.items() if 100<=h<108]
        for (t,g),(u,h) in itertools.combinations(cells.items(),2):
            c,d=rows[panel][t],rows[panel][u]
            boundaries=[b for at,b in cuts if t<=at<u]
            alternatives=[tuple((b,s) for b in boundaries) for s in sorted({c,d})]
            edges.append((g,h,(t-u)%83,c==d,alternatives))
    edges.sort(key=lambda e:(not e[3],bool(e[4] and e[4][0])))
    seen=set()
    def visit(touches):
        if len(seen)>=budget:return 'cap'
        if touches in seen:return 'excluded'
        seen.add(touches)
        options=conflict(edges,touches)
        if options is None:return 'survives'
        for b,s in options:
            if sum(x==b for x,_ in touches)<2:
                status=visit(touches|{(b,s)})
                if status!='excluded':return status
        return 'excluded'
    return visit(frozenset()),len(seen)


def exact(rows,edited,timeout):
    import z3
    solver=z3.Solver()
    solver.set(timeout=timeout)
    panels=layout(edited)
    types=sorted(set().union(*(set(d.values()) for d in panels.values())))
    heads={h:z3.Int(f'h{h}') for h in types}
    def coordinate(v):
        solver.add(v>=0,v<83)
        return v
    for v in heads.values():coordinate(v)
    # Rotational gauge symmetry permits fixing one ordinary head.
    solver.add(heads[-18]==0)
    roots={}
    swaps={}
    for panel,cells in panels.items():
        active=[]
        slots={}
        start=min(cells)
        segments=[{}]
        for t,h in cells.items():
            elapsed=t-start
            linear=heads[h]+elapsed
            pos=z3.If(linear>=83,linear-83,linear)
            c=rows[panel][t]
            segment=segments[-1]
            if c in segment:
                solver.add(segment[c]==pos)
            else:
                segment[c]=pos
            for index,prior in enumerate(segments[:-1]):
                if c in prior:
                    old=prior[c]
                    for a,b in active[index:]:
                        old=z3.If(old==a,b,z3.If(old==b,a,old))
                    solver.add(old==pos)
            for a,b in reversed(active):
                pos=z3.If(pos==a,b,z3.If(pos==b,a,pos))
            if c not in slots:slots[c]=coordinate(z3.Int(f'{panel}s{c}'))
            solver.add(slots[c]==pos)
            if 100<=h<108:
                a,b=(coordinate(z3.Int(f'{panel}{x}{t}')) for x in 'ab')
                solver.add(a<=b)
                active.append((a,b))
                segments.append({})
                swaps[h]=(a,b,t-start)
        solver.add(z3.Distinct(list(slots.values())))
        for segment in segments:
            if segment:solver.add(z3.Distinct(list(segment.values())))
        roots[panel]=slots
    # A head determines the move. Compare swaps in the physical, rotating frame.
    moves={}
    for h,(a,b,elapsed) in swaps.items():
        def unrotate(x):
            return z3.If(x>=elapsed,x-elapsed,x-elapsed+83)
        moves[h]=unrotate(a),unrotate(b)
    for h,(a,b) in moves.items():
        for g in types:
            if h==g:continue
            compatible=(a==b)
            if g in moves:
                c,d=moves[g]
                compatible=z3.Or(z3.And(a==b,c==d),z3.And(a==c,b==d),z3.And(a==d,b==c))
            solver.add(z3.Implies(heads[h]==heads[g],compatible))
    result=str(solver.check())
    if result!='sat':return dict(status=result)
    model=solver.model()
    val=lambda x:model.eval(x).as_long()
    hs={h:val(x) for h,x in heads.items()}
    keys={hs[h]:[(val(x)-elapsed)%83 for x in (a,b)] for h,(a,b,elapsed) in swaps.items()}
    decks={}
    for panel,cells in panels.items():
        slots={val(v):c for c,v in roots[panel].items()}
        spare=iter(sorted(set(range(83))-set(slots.values())))
        deck=[slots[i] if i in slots else next(spare) for i in range(83)]
        decks[panel]=deck.copy()
        for t,h in cells.items():
            assert deck[hs[h]]==rows[panel][t]
            if hs[h] in keys:
                a,b=keys[hs[h]]
                deck[a],deck[b]=deck[b],deck[a]
            deck=deck[1:]+deck[:1]
    key=dict(roots=decks,swaps=keys,heads=hs)
    return dict(status='replayed',key=key,key_sha256=hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest())


def plant(edited,seed):
    rng=random.Random(seed)
    panels=layout(edited)
    types=sorted(set().union(*(set(d.values()) for d in panels.values())))
    heads=dict(zip(types,rng.sample(range(83),len(types))))
    rows={}
    for name,cells in panels.items():
        deck=rng.sample(range(83),83)
        rows[name]=[None]*(max(cells)+1)
        for t,h in cells.items():
            rows[name][t]=deck[heads[h]]
            if 100<=h<108:
                a,b=rng.sample(range(83),2)
                deck[a],deck[b]=deck[b],deck[a]
            deck=deck[1:]+deck[:1]
    return rows

def dense_control():
    # Several different ordinary heads repeatedly visit the same clock slots.
    # Place swaps next to the following read so their effects are observable.
    edited=(7,10)
    rng=random.Random(12)
    cells=layout(edited)
    types=set().union(*(set(d.values()) for d in cells.values()))
    heads={h:(-h+4*(h%3))%83 for h in types if h<100}
    for h in sorted(types-heads.keys()):
        heads[h]=min(set(range(83))-set(heads.values()))
    rows={}
    for name,ds in cells.items():
        deck=rng.sample(range(83),83)
        rows[name]=[None]*(max(ds)+1)
        for t,h in ds.items():
            rows[name][t]=deck[heads[h]]
            if 100<=h<108:
                a=heads[ds[t+1]]
                b=(a+1)%83
                deck[a],deck[b]=deck[b],deck[a]
            deck=deck[1:]+deck[:1]
    result=exact(rows,edited,20000)
    result['input_sha256']=hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()
    return result


def exact_job(job):
    rows,p,timeout=job
    return str(p),exact(rows,p,timeout)


if __name__=='__main__':
    source=ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    pairs=list(itertools.combinations(range(16),2))
    controls=[screen(plant(pair,37),pair,80) for pair in pairs]
    assert all(r!='excluded' for r,_ in controls)
    result={str(pair):screen(rows,pair,80) for pair in pairs}
    for p in pairs:
        if result[str(p)][0]=='cap':
            result[str(p)]=screen(rows,p,4000)
    print(Counter(s for s,n in result.values()),flush=True)
    order=sorted([p for p in pairs if result[str(p)][0]=='survives'],key=lambda p:(result[str(p)][1],p))
    print(order[:10],flush=True)
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__),Path(__file__).with_name('four_copy_swap_support.py'),Path(__file__).with_name('four_copy_ordinary_orbits.py'))}
    out=dict(screen=result,controls=controls,coordinates='raw W1 50/80 E2 55/90 offsets [-18,16), edits at relative 0..15',sha256=hashes,exact={})
    path=Path(__file__).with_suffix('.json')
    path.write_text(json.dumps(out))
    from concurrent.futures import ProcessPoolExecutor
    import z3
    out['z3']=z3.get_version_string()
    out['dense_control']=dense_control()
    jobs=[(plant(order[0],37),order[0],20000)]+[(rows,p,10000) for p in pairs if result[str(p)][0]!='excluded']
    with ProcessPoolExecutor(max_workers=10) as pool:
        for index,(pair,answer) in enumerate(pool.map(exact_job,jobs)):
            if index==0:out['exact_plant']=answer
            else:out['exact'][pair]=answer
            path.write_text(json.dumps(out))
    print(Counter(v['status'] for v in out['exact'].values()),flush=True)
