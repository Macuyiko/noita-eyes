"""Census of the three-card residue marker under all relative panel entry phases."""
from collections import Counter
from hashlib import sha256
from itertools import product,permutations
import json
from pathlib import Path
from fixed_marker_sources import source


def bits(mask):
    while mask:
        b = mask & -mask
        yield b.bit_length()-1
        mask ^= b


def scan(rows):
    full = (1<<83)-1
    available = []
    for row in rows:
        by_residue = [sum(1<<c for c in set(row[i::3])) for i in range(3)]
        available.append([full^m for m in by_residue])
    hist = Counter()
    triplets = Counter()
    mandatory = Counter()
    count_by_phase = {}
    with17 = 0
    with_w1_ties = 0
    examples = {}
    for tail in product(range(3),repeat=8):
        phases = (0,*tail)
        allowed = [full]*3
        for p,phase in enumerate(phases):
            for x in range(3):
                allowed[x] &= available[p][(2-x-phase)%3]
        layouts = [tr for tr in product(*(bits(m) for m in allowed)) if len(set(tr))==3]
        count_by_phase[phases] = len(layouts)
        hist[len(layouts)] += 1
        sets = {tuple(sorted(v)) for v in layouts}
        triplets.update(sets)
        if sets:
            common = set.intersection(*(set(tr) for tr in sets))
            mandatory.update(common)
            with17 += any(17 in tr for tr in sets)
            # W1 has 48->17 twice at lag 30. At the same clock phase, distinct
            # labels cannot have the same head if either belongs to the cycle.
            with_w1_ties += any(17 not in tr and 48 not in tr for tr in sets)
        if phases==(0,)*9 or 'without17' not in examples and any(17 not in tr for tr in sets):
            if phases==(0,)*9:
                examples['shared'] = sorted(layouts)
            else:
                triple = next(tr for tr in layouts if 17 not in tr)
                assert all((triple.index(c)+t+phases[p])%3 in (0,1)
                    for p,row in enumerate(rows) for t,c in enumerate(row) if c in triple)
                examples['without17'] = dict(phases=phases,placement=triple)
    def clock(order):
        phases = [0]*9
        t = 0
        for p in order:
            phases[p] = t%3
            t += len(rows[p])
        return tuple((v-phases[0])%3 for v in phases)
    orders = Counter(clock(order) for order in permutations(range(9)))
    order_hist = Counter()
    for v,n in orders.items():
        order_hist[count_by_phase[v]] += n
    listed = clock(range(9))
    opts = [[c for c in range(83) if all((x+listed[p]+t)%3!=2
             for p,row in enumerate(rows) for t,v in enumerate(row) if v==c)] for x in range(3)]
    continued = [tr for tr in product(*opts) if len(set(tr))==3]
    assert len(continued)==count_by_phase[listed]
    return dict(histogram=hist,possible_sets=len(triplets),phases_with_17=with17,
                phases_without_marker_obstruction_to_w1_ties=with_w1_ties,
                phases_requiring_17=mandatory[17],phases_with_any_mandatory_label=dict(mandatory),
                common_rank_at_least=sum(n for k,n in hist.items() if k>=count_by_phase[(0,)*9]),
                listed_order=dict(phases=listed,layouts=count_by_phase[listed],placements=continued),
                continuous_order_histogram=order_hist,examples=examples)


if __name__ == '__main__':
    rows = list(json.loads(source.read_bytes())['full'].values())
    results = {s:scan([r[s:] for r in rows]) for s in (0,1)}
    for s,r in results.items():
        assert len(r['examples']['shared'])==12 and sum(r['histogram'].values())==6561
        print(s,'no layout',r['histogram'][0],'17 possible/necessary',r['phases_with_17'],r['phases_requiring_17'],
              '12 or more',r['common_rank_at_least'],'distinct triples',r['possible_sets'],
              'continuous recorded order',r['listed_order'],'no-fit orders',r['continuous_order_histogram'][0])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='nine raw0:end and raw1:end; normalized first entry phase 0; stored panel order',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})))
