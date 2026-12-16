"""Minimum label pool meeting every window longer than the source's longest word."""
from hashlib import sha256
import json
from pathlib import Path
from pysat.card import CardEnc
from pysat.solvers import Cadical195
from fixed_marker_sources import sources,source


def cover(rows,cap):
    windows = {tuple(sorted(set(r[i:i+cap+1]))) for r in rows for i in range(len(r)-cap)}
    clauses = [[c+1 for c in win] for win in sorted(windows)]
    results = []
    for k in range(1,84):
        bound = CardEnc.atmost(list(range(1,84)),k,top_id=83)
        with Cadical195(bootstrap_with=clauses+bound.clauses) as sat:
            sat.conf_budget(200000)
            ok = sat.solve_limited()
            test = dict(k=k,status={None:'UNKNOWN',True:'SAT',False:'UNSAT'}[ok])
            results.append(test)
            if ok:
                pool = {x-1 for x in sat.get_model() if 1<=x<=83}
                assert len(pool)<=k and all(pool.intersection(w) for w in windows)
                test['pool'] = sorted(pool)
                break
    return results


if __name__ == '__main__':
    panels = list(json.loads(source.read_bytes())['full'].values())
    controls = cover([[0,1,2,3,4,5]],1)
    assert [r['status'] for r in controls]==['UNSAT','UNSAT','SAT']
    results = {}
    for s in (0,1):
        for path in sources:
            longest = max(map(len,path.read_text(encoding='utf8').split()))
            results[f'{s}/{longest}'] = cover([r[s:] for r in panels],longest)
            print(s,longest,results[f'{s}/{longest}'],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='all nine raw0:end and raw1:end; previously examined; windows remain within a panel',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,*sources,Path(__file__))})))
