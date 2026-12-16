"""Determine which separator decisions are forced at each hypothesized word cap."""
from hashlib import sha256
import json
from pathlib import Path
from pysat.solvers import Cadical195
from fixed_marker_sources import source


def backbone(rows,cap):
    pairs = {tuple(sorted((a,b))) for r in rows for a,b in zip(r,r[1:])}
    windows = {tuple(sorted(set(r[i:i+cap+1]))) for r in rows for i in range(len(r)-cap)}
    with Cadical195(bootstrap_with=[[-1-a,-1-b] for a,b in sorted(pairs)]+
                     [[1+c for c in w] for w in sorted(windows)]) as sat:
        assert sat.solve()
        model = set(sat.get_model())
        forced = {'space':[],'letter':[]}
        for c in range(83):
            is_space = c+1 in model
            if not sat.solve(assumptions=[-1-c if is_space else 1+c]):
                forced['space' if is_space else 'letter'].append(c)
    return forced


if __name__ == '__main__':
    rows = list(json.loads(source.read_bytes())['full'].values())
    results = {f'{s}/{k}':backbone([r[s:] for r in rows],k)
               for s in (0,1) for k in (16,17,18,19,20)}
    print({k:(v['space'],len(v['letter'])) for k,v in results.items()})
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='all nine raw0:end and raw1:end; previously examined',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})))
