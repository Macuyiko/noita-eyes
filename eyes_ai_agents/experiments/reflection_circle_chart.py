"""Unrestricted common-deck two-reflection solver via circular intervals."""
from pathlib import Path
import hashlib,json,random
from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent
N=83
def solve(rows,classes,width,budget,known=None):
    pool=IDPool()
    formula=[]
    heads={h:b for b,g in enumerate(classes) for h in g}
    # y=28*x, inverse x=3*y. Encode y>=j also at endpoints.
    def ge(c,j): return pool.id(('ge',c,j))
    occupied=[[] for _ in range(N)]
    for c in range(N):
        formula.extend([[ge(c,0)],[-ge(c,N)]])
        for j in range(N):
            a,z=ge(c,j),ge(c,j+1)
            formula.append([-z,a])
            at=pool.id(('at',c,j))
            formula.append([-a,z,at])
            occupied[j].append(at)
        if known is not None:
            i=28*known.index(c)%N
            formula.extend([[ge(c,i)],[-ge(c,i+1)]])
    for values in occupied:
        formula.extend(CardEnc.atmost(values,1,vpool=pool).clauses)
    arcs={}
    for s in (1,-1):
        for k in range(N):
            for b,hs in enumerate(classes):
                indices={28*(k+s*h)%N for h in hs}
                lo,= [y for y in indices if (y-1)%N not in indices]
                hi=(lo+len(indices)-1)%N
                assert {(lo+i)%N for i in range(len(indices))}==indices
                arcs[s,k,b]=lo,hi
    nodes={():0}
    def phase(i,k):return pool.id(('phase',i,k))
    formula.append([phase(0,0)])
    for row in rows:
        prefix=()
        for t,c in enumerate(row[:width]):
            parent=nodes[prefix];prefix+=c,
            if prefix in nodes:continue
            i=len(nodes);nodes[prefix]=i
            move=pool.id(('move',i))
            s=(-1)**t
            for k in {v%N for v in range(-(t//2),(t+1)//2+1)}:
                for b in (0,1):
                    cond=[-phase(parent,k),move if b==0 else -move]
                    formula.append(cond+[phase(i,(k+s*b)%N)])
                    lo,hi=arcs[s,k,b]
                    left,right=ge(c,lo),-ge(c,hi+1)
                    if lo<=hi: formula.extend([cond+[left],cond+[right]])
                    else: formula.append(cond+[left,right])
    with Solver(name='cadical195',bootstrap_with=formula) as solver:
        solver.conf_budget(budget)
        status=solver.solve_limited()
        result=dict(status=status,width=width,stats=solver.accum_stats(),clauses=len(formula))
        if status:
            model=set(solver.get_model())
            slots=[3*max(j for j in range(N) if ge(c,j) in model)%N for c in range(N)]
            assert set(slots)==set(range(N))
            replay=[]
            for row in rows:
                deck=[slots.index(x) for x in range(N)]
                count=0
                for c in row:
                    h=deck.index(c)
                    if h not in heads:break
                    deck=[deck[(heads[h]-x)%N] for x in range(N)]
                    count+=1
                assert count>=min(width,len(row))
                replay.append(count)
            result.update(slots=slots,replay=replay)
        return result

def main():
    source=HERE.parent/'data/corpus.json'
    layout=HERE/'reflection_fork_return.json'
    rows=[r[1:] for r in json.loads(source.read_bytes())['full'].values()]
    classes=json.loads(layout.read_bytes())['heads_by_class']
    rng=random.Random(1868);deck=rng.sample(range(N),N);plants=[]
    for row in rows:
        d=deck[:];out=[]
        for _ in row:
            b=rng.randrange(2);h=rng.choice(classes[b]);out.append(d[h]);d=[d[(b-x)%N] for x in range(N)]
        plants.append(out)
    gate=solve(plants,classes,200,15000,deck)
    assert gate['status']
    results={}
    for name,data in [('plant',plants),('target',rows),('reverse',[r[::-1] for r in rows])]:
        results[name]=[solve(data,classes,w,15000) for w in (12,24,40,200)]
    return dict(results=results,pinned_gate=gate,frame='common reset at raw1, prefixes of each body; reverse bodies for control',
                budget=15000,seed=1868,plantkey=hashlib.sha256(bytes(deck)).hexdigest(),
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,layout,Path(__file__))})

if __name__=='__main__':print(json.dumps(main()))
