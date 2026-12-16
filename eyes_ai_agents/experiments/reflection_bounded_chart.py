"""Exact bounded-offset two-reflection decoder with slot-signature capacities."""
from pathlib import Path
import hashlib,json,random
from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver
HERE=Path(__file__).resolve().parent

def test(rows,heads,radius,conflicts):
    pool=IDPool()
    formula=[]
    states=range(-radius,radius+1)
    contexts=[(sgn,k) for sgn in (1,-1) for k in states]
    groups={}
    for slot in range(83):
        sig=tuple(heads.get((s*(slot-k))%83,-1) for s,k in contexts)
        groups.setdefault(sig,[]).append(slot)
    sigs=list(groups)
    def one(opts):
        formula.append(opts)
        if len(opts)>1:
            formula.extend(CardEnc.atmost(opts,1,vpool=pool).clauses)
    def group(c,g):return pool.id(('g',c,g))
    for c in range(83):one([group(c,g) for g in range(len(sigs))])
    for g,sig in enumerate(sigs):
        formula.extend(CardEnc.atmost([group(c,g) for c in range(83)],len(groups[sig]),vpool=pool).clauses)
    nodes={():0}
    def phase(i,k):return pool.id(('p',i,k))
    formula.append([phase(0,0)])
    one([phase(0,k) for k in states])
    for row in rows:
        prefix=()
        for t,c in enumerate(row):
            parent=nodes[prefix]
            prefix=prefix+(c,)
            if prefix in nodes:continue
            i=len(nodes);nodes[prefix]=i
            one([phase(i,k) for k in states])
            s=(-1)**t
            for k in states:
                index=contexts.index((s,k))
                for g,sig in enumerate(sigs):
                    b=sig[index]
                    clause=[-phase(parent,k),-group(c,g)]
                    if b>=0 and k+s*b in states:clause.append(phase(i,k+s*b))
                    formula.append(clause)
    with Solver(name='g4',bootstrap_with=formula) as solver:
        solver.conf_budget(conflicts)
        status=solver.solve_limited()
        stats=solver.accum_stats()
        out=dict(status=status,groups=len(sigs),conflicts=stats['conflicts'],decisions=stats['decisions'])
        if status:
            model=set(solver.get_model())
            slots={}
            for g,sig in enumerate(sigs):
                chosen=[c for c in range(83) if group(c,g) in model]
                assert len(chosen)==len(groups[sig])
                slots.update(zip(chosen,groups[sig]))
            for row in rows:
                k=0
                for t,c in enumerate(row):
                    s=(-1)**t;b=heads[(s*(slots[c]-k))%83]
                    k+=s*b
                    assert abs(k)<=radius
            out['slot_chart']=[slots[i] for i in range(83)]
        return out

def main():
    source=HERE.parent/'data/corpus.json'
    layout=HERE/'reflection_fork_return.json'
    rows=[r[1:] for r in json.loads(source.read_bytes())['full'].values()]
    classes=json.loads(layout.read_bytes())['heads_by_class']
    heads={h:b for b,g in enumerate(classes) for h in g}
    rng=random.Random(1867);deck=rng.sample(range(83),83)
    plant=[]
    for row in rows:
        k=0;d=deck[:];out=[]
        for t in range(len(row)):
            b=rng.choice([b for b in (0,1) if abs(k+(-1)**t*b)<=2])
            h=rng.choice(classes[b]);out.append(d[h]);d=[d[(b-x)%83] for x in range(83)]
            k+=(-1)**t*b
        plant.append(out)
    # The known deck must pass an independent decoder on every planted cell.
    for row in plant:
        k=0
        for t,c in enumerate(row):
            s=(-1)**t;k+=s*heads[(s*(deck.index(c)-k))%83];assert abs(k)<=2
    results={name:[test(data,heads,r,10000) for r in range(4)] for name,data in
             [('target',rows),('plant',plant),('reversed',[row[::-1] for row in rows])]}
    for name,data in [('target',rows),('plant',plant),('reversed',[row[::-1] for row in rows])]:
        for r in range(4,7):
            results[name].append(test(data,heads,r,500000))
    assert all(v['status'] is not False for v in results['plant'][2:])
    return dict(results=results,frame='raw [1,end), common identity entry, signed offset bounded including last update',
                budget='10000 conflicts for radii 0..3, 500000 for radii 4..6',seed=1867,plantkey=hashlib.sha256(bytes(deck)).hexdigest(),
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,layout,Path(__file__))})

if __name__=='__main__':print(json.dumps(main()))



