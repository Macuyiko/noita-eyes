"""Leave-panel and leave-group phase forecasts, conditional on full-fit multiplicity."""
from collections import Counter
from hashlib import sha256
from itertools import permutations,product
import json
from pathlib import Path
from fixed_marker_sources import source

groups = [(0,1,2),(3,4,5),(6,7,8)]


def catalog(rows):
    av = []
    for row in rows:
        av.append([(1<<83)-1 ^ sum(1<<c for c in set(row[i::3])) for i in range(3)])
    def slots(phases,exclude=()):
        slots = [(1<<83)-1]*3
        for p,phase in enumerate(phases):
            if p not in exclude:
                for x in range(3):
                    slots[x] &= av[p][(2-x-phase)%3]
        return slots
    def count(masks):
        a,b,c = masks
        return (a.bit_count()*b.bit_count()*c.bit_count()-(a&b).bit_count()*c.bit_count()
                -(a&c).bit_count()*b.bit_count()-(b&c).bit_count()*a.bit_count()+2*(a&b&c).bit_count())
    counts = {(0,*t):count(slots((0,*t))) for t in product(range(3),repeat=8)}
    def clock(order):
        phases = [0]*9
        elapsed = 0
        for p in order:
            phases[p] = elapsed%3
            elapsed += len(rows[p])
        return tuple((x-phases[0])%3 for x in phases)
    def alternatives(phases,group):
        vals = []
        for shift in range(3):
            q = [((x+shift)%3 if p in group else x) for p,x in enumerate(phases)]
            vals.append(counts[tuple((x-q[0])%3 for x in q)])
        return vals
    def scores(phases,folds):
        forecasts = [alternatives(phases,g) for g in folds]
        return sum(a>max(b,c) for a,b,c in forecasts),sum(a>0 and b==c==0 for a,b,c in forecasts)
    orders = Counter(clock(o) for o in permutations(range(9)))
    folds = [(p,) for p in range(9)]
    out = {}
    for name,q in [('reset',(0,)*9),('listed',clock(range(9)))]:
        rec = {}
        for label,ff in [('panels',folds),('groups',groups)]:
            rec[label] = []
            for g in ff:
                opts = slots(q,g)
                layouts = [v for v in product(*[[i for i in range(83) if mask>>i&1] for mask in opts])
                           if len(set(v))==3]
                assert len(layouts)==count(opts)
                forced = sorted(set.intersection(*(set(v) for v in layouts)))
                alt = alternatives(q,g)
                # Directly score every frozen layout on the held cells.
                for delta,expected in enumerate(alt):
                    lookup = [set(row[(2-x-q[p]-delta)%3::3]) for p in g for x in range(3)
                              for row in [rows[p]]]
                    assert expected==sum(all(v[i%3] not in observed for i,observed in enumerate(lookup))
                                         for v in layouts)
                rec[label].append(dict(held=g,trained=len(layouts),forced=forced,surviving=alt))
            strict,unique = scores(q,ff)
            comparable = Counter()
            for phase,freq in orders.items():
                if counts[phase]==counts[q]:
                    comparable[scores(phase,ff)] += freq
            rec[label+'_summary'] = dict(strict=strict,unique=unique,
                matched_orders=sum(comparable.values()),
                at_least_strict=sum(n for (s,u),n in comparable.items() if s>=strict),
                at_least_unique=sum(n for (s,u),n in comparable.items() if u>=unique))
        out[name] = rec
    return out


if __name__ == '__main__':
    rows = list(json.loads(source.read_bytes())['full'].values())
    results = {s:catalog([r[s:] for r in rows]) for s in (0,1)}
    for s,r in results.items():
        for method,v in r.items():
            print(s,method,v['panels_summary'],v['groups_summary'],'E5',v['panels'][-1])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='nine raw0:end and raw1:end; eight-panel and three-group retrospective folds; all 9! orders',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})))
