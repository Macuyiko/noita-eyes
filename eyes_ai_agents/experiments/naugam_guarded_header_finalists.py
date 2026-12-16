"""Join exact prefixes and all two-card root relations on the last rotating cases."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import numpy as np
from pysat.solvers import Cadical195
from naugam_guarded_header_prefix import prefix_formula,src
from naugam_header_pair_cuts import groups,prune
from naugam_relative_cuts import domains,trie


def run(case):
    k,d,a=case
    s=(k-d)%83
    full=json.loads(src.read_bytes())['full']
    rows=[r[1:] for r in full.values()]
    headers=[r[0] for r in full.values()]
    cuts=[a*(h-headers[0])%83 for h in headers]
    ds=domains(trie(rows),cuts,83,d,s,k)
    sets=np.array([[bool(mask & (1<<j)) for j in range(83)] for mask in ds])
    rules=list(groups(rows,cuts,list(combinations(range(83),2)),83,d,s,k))
    if not prune(sets,rules):
        return dict(status='UNSAT by root propagation')
    cnf,ids=prefix_formula(rows,cuts,d,s,k,24)
    for c,vs in ids.items():
        cnf.extend([[-v] for x,v in vs.items() if not sets[c,x]])
    for (c,b),matrix in rules:
        right=np.flatnonzero(sets[b])
        for x in np.flatnonzero(sets[c]):
            subset=right[matrix[x,right]]
            if len(subset)<len(right):
                cnf.append([-ids[c][x],*[ids[b][y] for y in subset]])
    branches={}
    c=rows[0][0]
    with Cadical195(bootstrap_with=cnf) as sat:
        for x in np.flatnonzero(sets[c]):
            sat.conf_budget(180000)
            ok=sat.solve_limited(assumptions=[ids[c][x]])
            branches[int(x)]={True:'SAT',False:'UNSAT',None:'UNKNOWN'}[ok]
            print(case,int(x),branches[int(x)],flush=True)
    return dict(status='UNSAT' if set(branches.values())=={'UNSAT'} else 'open',branches=branches)


if __name__=='__main__':
    base=Path(__file__).with_name('naugam_guarded_header_prefix.json')
    old=json.loads(base.read_bytes())['results']
    cases=[tuple(map(int,c.split('/'))) for c,v in old.items() if v['status']=='UNKNOWN']
    rotating=[c for c in cases if c[0]!=c[1]]
    with ProcessPoolExecutor(max_workers=2) as pool:
        results=dict(zip(('/'.join(map(str,c)) for c in rotating),pool.map(run,rotating)))
    # For every S=0 case with guarded read and mate windows disjoint, the
    # same two cards alternate on each fixed pair throughout one panel.
    full=json.loads(src.read_bytes())['full']
    section=full['W3'][76:83]
    assert section==[37,0,37,5,38,55,37]
    print(results,flush=True)
    paths=(src,base,Path(__file__),*[Path(__file__).with_name(s+'.py') for s in (
        'naugam_guarded_header_prefix','naugam_header_pair_cuts','naugam_relative_cuts')])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        zero_spin_cases=[c for c in cases if c[0]==c[1]],zero_spin_W3_raw_76_83=section,
        coordinates='All raw[1,end), exact raw[1,25), all two-card full-trie root tables, distinct physical root slots, no PT ties.',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
