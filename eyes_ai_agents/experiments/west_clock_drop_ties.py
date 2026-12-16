import itertools,json
from pathlib import Path
from hashlib import sha256
from west_clock_pack import shapes
if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'west_clock_pack.py',Path(__file__)]
    panels=json.loads(files[0].read_bytes())['full']
    rows={p:panels[p] for p in ('E4','E5','W4')}
    base=[('E5',i,'W4',i+1+(i>=66)) for i in range(33,99)]
    case=lambda i:('E4',i,'W4',i+3)
    # Work with a set of dropped columns, adding branches only on an irreducible
    # failing subset. Any feasible assignment must omit a member of that set.
    frontier={()};cores=[];survivors=[]
    for depth in range(35):
        nxt=set()
        for deleted in sorted(frontier):
            kept=[i for i in range(68,102) if i not in deleted]
            def reason(xs):return shapes(rows,base+[case(i) for i in xs])[1]
            if reason(kept) is None:
                survivors.append(deleted);continue
            core=kept.copy()
            for i in kept:
                trial=[q for q in core if q!=i]
                if reason(trial):core=trial
            assert core
            cores.append(dict(removed=deleted,core=core,why=reason(core)))
            for i in core:nxt.add(tuple(sorted((*deleted,i))))
        if survivors:break
        frontier=nxt
    print(depth,len(survivors),survivors[:16],cores[:5],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(minimum_omissions_in_relaxation=depth,survivors=survivors,cores=cores,coords='Complete E4,E5,W4 raw0 pure right rotation with private roots, guard; 66 fixed E5/W4 input ties, optional 34 E4/W4 ties E4 raw[68:102) to West +3. Conditions tested: origin consistency, same-panel origin collisions and adjacent forced reads within each connected component. Exhaustive hitting via obstruction subsets; survival necessary only.',hashes={str(p.relative_to(here.parent)):sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
