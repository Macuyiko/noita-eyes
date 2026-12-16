"""Binary cuts separate unordered endpoint pairs on any finite graph."""
import hashlib
import json
import random
import sys
from itertools import groupby
from pathlib import Path
from pysat.formula import IDPool
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from eyes import load_corpus, parse_transcription


def test(rows, partition=False):
    pool = IDPool()
    clauses = []
    labels = sorted({x for row in rows for x in row})
    # lo = both endpoints are 1; hi = at least one endpoint is 1.
    for n, row in enumerate(rows):
        for j, c in enumerate(row):
            x,y = [pool.id(('gap',n,t)) for t in (j,j+1)]
            lo,hi = [pool.id((k,c)) for k in ('lo','hi')]
            clauses.extend([[-lo,x],[-lo,y],[lo,-x,-y],
                            [hi,-x],[hi,-y],[-hi,x,y]])
    # At least one of AND/OR must vary across the used labels.
    flag = pool.id('choose')
    for choice,k in [(flag,'lo'),(-flag,'hi')]:
        variables = [pool.id((k,c)) for c in labels]
        clauses.extend([[-choice,*variables],[-choice,*[-v for v in variables]]])
    with Solver(name='cadical195',bootstrap_with=clauses) as s:
        if not s.solve():
            return [labels] if partition else False
        m=set(s.get_model())
        if partition:
            pending=[labels]
            finished=[]
            while pending:
                block=pending.pop()
                if len(block)==1:
                    finished.append(block)
                    continue
                guard=pool.id(('guard',tuple(block)))
                side=pool.id(('side',tuple(block)))
                for choice,k in [(side,'lo'),(-side,'hi')]:
                    vs=[pool.id((k,c)) for c in block]
                    s.add_clause([-guard,-choice,*vs])
                    s.add_clause([-guard,-choice,*[-v for v in vs]])
                if not s.solve(assumptions=[guard]):
                    finished.append(block)
                    continue
                witness=set(s.get_model())
                groups={}
                for c in block:
                    code=sum(pool.id((k,c)) in witness for k in ('lo','hi'))
                    groups.setdefault(code,[]).append(c)
                assert len(groups)>1
                pending.extend(groups.values())
            return sorted(finished,key=lambda b:(-len(b),b))
    pairs={}
    for n,row in enumerate(rows):
        for j,c in enumerate(row):
            pair=tuple(sorted(pool.id(('gap',n,t)) in m for t in (j,j+1)))
            assert pairs.setdefault(c,pair)==pair
    assert len(set(pairs.values()))>1
    return True


def main():
    data=load_corpus()
    parsed,coords=parse_transcription()
    assert parsed==data
    rng=random.Random(1355001)
    # Compare SAT against explicit enumeration of all binary gap assignments.
    from itertools import product
    for n in range(2,7):
        for _ in range(30):
            row=[rng.randrange(3) for _ in range(n)]
            def ok(bits):
                p={}
                for i,c in enumerate(row):
                    edge=bits[i]+bits[i+1]
                    if p.setdefault(c,edge)!=edge:
                        return False
                return len(set(p.values()))>1
            assert test([row])==any(ok(b) for b in product(range(2),repeat=n+1))
    results=[]
    controls=[]
    for skip in (0,1):
        cases={k:[] for k in ('panel','band','lanes')}
        lengths={}
        for name,row in data.items():
            lengths[name]=[]
            cases['panel'].append(row[skip:])
            for band,g in groupby(enumerate(coords[name]),key=lambda v:min(r for r,c in v[1])//2):
                indices=[i for i,tri in g]
                lengths[name].append(len(indices))
                cases['band'].append([row[i] for i in indices if i>=skip])
                for lane in range(2):
                    cases['lanes'].append([row[i] for i in indices[lane::2] if i>=skip])
        for mode,rows in cases.items():
            assert sum(map(len,rows))==sum(map(len,data.values()))-9*skip
            # Physical undirected graph with 83 differently named edges on a ring.
            plant=[]
            for row in rows:
                pos=rng.randrange(83)
                stream=[]
                for _ in row:
                    direction=rng.choice([-1,1])
                    stream.append((pos-(direction<0))%83)
                    pos=(pos+direction)%83
                plant.append(stream)
            assert test(plant)
            blocks=test(rows,True)
            results.append(dict(skip=skip,mode=mode,streams=len(rows),classes=blocks))
            print(skip,mode,len(blocks),[len(b) for b in blocks[:8]],flush=True)
        if skip==0:
            for seed in range(32):
                chooser=random.Random(1355100+seed)
                alt={'band':[],'lanes':[]}
                for name,row in data.items():
                    sizes=lengths[name].copy()
                    chooser.shuffle(sizes)
                    start=0
                    for size in sizes:
                        band=row[start:start+size]
                        alt['band'].append(band)
                        alt['lanes'].extend([band[::2],band[1::2]])
                        start+=size
                    assert start==len(row)
                controls.append({k:len(test(v,True)) for k,v in alt.items()})
    inputs=[ROOT/'data/corpus.json',ROOT/'data/raw/messages.txt',ROOT/'eyes.py',Path(__file__)]
    print('controls', {k:(min(c[k] for c in controls),max(c[k] for c in controls),
           sum(c[k]>=len(next(r['classes'] for r in results if r['mode']==k and r['skip']==0)) for c in controls)) for k in ('band','lanes')})
    (HERE/'result.json').write_text(json.dumps(dict(results=results,controls=controls,coords='raw zero-based; original triangle band/lane retained',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}),indent=2)+'\n')


if __name__=='__main__':
    main()
