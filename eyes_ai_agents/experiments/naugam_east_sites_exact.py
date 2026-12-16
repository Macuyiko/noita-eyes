"""Check surviving seven-rooted-swap exclusions' eight-edit alternatives physically."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import gzip,json
from naugam_common_circle_minima import circular_model,cp_model,read,rows,source

here=Path(__file__).parent
patterns=here/"naugam_east_optimal_sites.json"
found=here/"naugam_east_sites_replay.json"
masks=json.loads(patterns.read_bytes())["remaining"]
examples=json.loads(found.read_bytes())["fits"]
def solve(i):
    if examples[i]:return dict(status="verified by replay",key=examples[i])
    words=[rows[q][21:43] for q in ("E4","E5")]
    model,initial,flags=circular_model(words,83)
    model.clear_objective()
    for j,f in enumerate(flags):model.add(f==int(j in masks[i]))
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=15
    solver.parameters.num_search_workers=4
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    with gzip.open(here/f"naugam_east_sites_exact_{i}.log.gz","wt") as log:
        solver.log_callback=log.write
        st=solver.solve(model)
    r=dict(status=solver.status_name(st),branches=solver.num_branches,seconds=solver.wall_time)
    if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        d=[None]*83
        for c,h in initial.items():d[solver.value(h)]=c
        extra=iter(sorted(set(range(83))-set(initial)))
        d=[next(extra) if c is None else c for c in d]
        for c in reversed(rows["E4"][1:21]):
            h=d.index(c);j=(h-1)%83;d[h],d[j]=d[j],d[h]
        tapes=[read(d,rows[q][1:43]) for q in ("E4","E5")]
        edits=[i+1 for i,(a,b) in enumerate(zip(*tapes)) if a!=b]
        assert edits==[21+t for t in masks[i]]
        r["key"]=dict(deck=d,sites=edits)
    return r
if __name__=="__main__":
    with ThreadPoolExecutor(max_workers=4) as pool:
        results=list(pool.map(solve,range(len(masks))))
    print([x["status"] for x in results])
    paths=[source,patterns,found,here/"naugam_common_circle_minima.py",Path(__file__)]
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(results=results,coordinates="Raw1 common deck, pair E4/E5 raw[21,43). Failed timeout retained, exact normalized swaps.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths})))
