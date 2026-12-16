"""Compare the clock marker with both preexposed N1056 W4/E5 flanks."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from fixed_marker_sources import source

panels = json.loads(source.read_bytes())['full']
prior = Path(__file__).with_name('three_card_entry_phases.json')
fits = json.loads(prior.read_bytes())['results']
flanks = [(34,33,33),(68,66,33)]


def project(cyc,s,phases,coords):
    p = lambda name:list(panels).index(name)
    def at(name,t):
        c = panels[name][t]
        if c in cyc:
            v = (cyc.index(c)+t-s+phases[p(name)])%3
            assert v<2
            return v
        return None
    bad = [(w,e) for w,e in coords if at('W4',w)!=at('E5',e)]
    return bad,[at('W4',35),at('E5',33)]


def scan(s):
    r = fits[str(s)]
    out = {}
    for mode,phases,layouts in [('reset',[0]*9,r['examples']['shared']),
                               ('continued',r['listed_order']['phases'],r['listed_order']['placements'])]:
        for policy in ('full','repeated'):
            coords = []
            for w,e,n in flanks:
                segment = panels['W4'][w:w+n]
                other = panels['E5'][e:e+n]
                assert all(segment.count(x)==other.count(y) for x,y in zip(segment,other))
                coords.extend((w+i,e+i) for i in range(n) if policy=='full' or segment.count(segment[i])>1)
            reports = [project(cyc,s,phases,coords) for cyc in layouts]
            failures = [set(bad) for bad,_ in reports]
            out[mode+'/'+policy] = dict(tested=len(coords),minimum=min(map(len,failures)),
                maximum=max(map(len,failures)),unavoidable=sorted(set.intersection(*failures)),
                independent_27_heads=[heads for _,heads in reports])
    return out


if __name__ == '__main__':
    result = {s:scan(s) for s in (0,1)}
    for s,r in result.items():
        for k,v in r.items():
            print(s,k,v['tested'],v['minimum'],v['maximum'],v['unavoidable'])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=result,
        coordinates='raw W4[34,67) and [68,101) vs E5[33,66) and [66,99); both flanks preexposed',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,prior,Path(__file__))})))
