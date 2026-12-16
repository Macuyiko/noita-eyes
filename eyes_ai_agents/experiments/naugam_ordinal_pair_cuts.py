"""Root-position CSP for the surviving linear panel-index cut rules."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import numpy as np
from pysat.solvers import Cadical195
from naugam_header_root_join import attempts,formula,groups,prune,domains,trie

src=Path(__file__).resolve().parents[1]/'data/corpus.json'
prior=Path(__file__).with_name('naugam_relative_cuts.json')


def check(slope):
    rows=[r[1:] for r in json.loads(src.read_bytes())['full'].values()]
    cuts=[i*slope%83 for i in range(9)]
    ds=domains(trie(rows),cuts,83,33,8,41)
    sets=np.array([[bool(mask & (1<<j)) for j in range(83)] for mask in ds])
    order=sorted(combinations(range(83),2),key=lambda ab:ds[ab[0]].bit_count()*ds[ab[1]].bit_count())
    rules=[]
    for pair,mat in groups(rows,cuts,order):
        rules.append((pair,mat))
        if not (mat & sets[pair[0]][:,None] & sets[pair[1]][None,:]).any():
            return dict(status='empty pair',tested=len(rules),pair=pair)
        if len(rules)%128==0 and not prune(sets,rules):
            return dict(status='propagation contradiction',tested=len(rules))
    if not prune(sets,rules):
        return dict(status='propagation contradiction',tested=len(rules))
    cnf,ids=formula(sets,rules)
    with Cadical195(bootstrap_with=cnf) as sat:
        sat.conf_budget(30000)
        ok=sat.solve_limited()
        if ok:
            model=set(sat.get_model())
            positions=[next(p for p,v in row.items() if v in model) for row in ids]
            failures=attempts(positions,rows,cuts)
            return dict(status='projection SAT',tested=len(rules),positions=positions,
                        first_failures=[(p,t+1) for p,t,_ in failures])
        return dict(status='projection UNSAT' if ok is False else 'UNKNOWN',tested=len(rules))


if __name__=='__main__':
    slopes=[s for s in json.loads(prior.read_bytes())['schedules']['ordinal']['globalpass'] if s]
    with ProcessPoolExecutor(max_workers=3) as pool:
        result=dict(zip(slopes,pool.map(check,slopes)))
    print({s:v['status'] for s,v in result.items()})
    sources=(src,prior,Path(__file__),*[Path(__file__).with_name(x+'.py') for x in (
        'naugam_header_root_join','naugam_header_pair_cuts','naugam_relative_cuts')])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=result,
        coordinates='All raw[1,end), ordinal in stored panel order, previously exposed, no PT equalities.',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in sources}),indent=1))
