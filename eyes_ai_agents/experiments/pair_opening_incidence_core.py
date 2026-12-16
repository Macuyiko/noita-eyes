import itertools,json
from pathlib import Path
from pair_opening_incidence_bridge import maps,projected,solve
from hashlib import sha256

def relations(c):
    return {tuple(sorted((a,b))) for group in c for a,b in itertools.combinations(group,2)}

if __name__=='__main__':
    src=Path('data/corpus.json');prior=Path('experiments/pair_static_second_break.json')
    p=json.loads(src.read_bytes())['full']; rows=list(p.values());known={c for r in rows for c in r[:7]}
    w=json.loads(prior.read_bytes())['witnesses']
    common=set.intersection(*(relations(projected(maps(p,r['breaks']),known,set(r['q']))) for r in w))
    tests={}
    print(len(common),flush=True)
    for omit in ((0,1),(0,2),(1,2),(3,5)):
        core=sorted(common)
        st=solve(rows,omit,core,10)['status']
        if st=='unsat':
            # Deletion minimization; retain a constraint on any unresolved trial.
            for eq in core.copy():
                subset=[x for x in core if x!=eq]
                if solve(rows,omit,subset,8)['status']=='unsat':core=subset
        tests[str(omit)]=dict(status=st,core=core)
        print(omit,st,len(core),core if len(core)<5 else '',flush=True)
    report=dict(tests=tests,shared=len(common),hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (src,prior,Path(__file__),Path(__file__).with_name('pair_opening_incidence_bridge.py'))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=1))
