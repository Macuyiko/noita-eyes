"""Enumerate minimal offsets to omit for one consistent relabeling across three flanks."""
import itertools,hashlib,json
from pathlib import Path
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json'
rows=json.loads(src.read_bytes())['full']
starts={'E4':68,'W4':71,'E5':69}
def solve(lo,hi):
    offsets=range(lo,hi)
    edges=[(i,j) for i,j in itertools.combinations(offsets,2)
           if len({rows[n][base+i]==rows[n][base+j] for n,base in starts.items()})>1]
    best=set(offsets);solutions=set()
    def visit(chosen):
        nonlocal best,solutions
        if len(chosen)>len(best):return
        for i,j in edges:
            if i not in chosen and j not in chosen:
                visit(chosen|{i})
                visit(chosen|{j})
                return
        if len(chosen)<len(best):best=chosen;solutions=set()
        solutions.add(tuple(sorted(chosen)))
    visit(set())
    for drop in solutions:
        sigs=[]
        for n,b in starts.items():
            kept=[rows[n][b+j] for j in offsets if j not in drop]
            sigs.append(tuple(kept.index(c) for c in kept))
        assert len(set(sigs))==1
    return dict(lo=lo,hi=hi,conflicts=edges,min_omissions=len(best),optimal=sorted(solutions))
results=[solve(a,b) for a,b in [(-1,31),(-3,34),(-11,34)]]
for r in results:print(r['lo'],r['hi'],r['min_omissions'],len(r['optimal']),r['optimal'][:4])
(here/'triple_anchor_flanks.json').write_text(json.dumps(dict(results=results,coords='offsets from E4 68, W4 71, E5 69, full raw0; half-open',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})))
