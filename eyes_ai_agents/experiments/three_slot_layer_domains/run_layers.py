import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / 'three_slot_common_opening'
sys.path.insert(0, str(PRIOR))
from run import CORPUS, NAMES, plant, sha
from exact import solve_centre
from audit import encode, read, transports


def layout(rows):
    links = {}
    for row in rows:
        for i, card in enumerate(row):
            before, after = tuple(row[:i]), tuple(row[:i+1])
            links[after] = (before, after, card)
    return sorted(links.values(), key=lambda edge: len(edge[1]))


def propagate(rows, chart, rounds=16):
    size = 2 * len(chart) + 1
    moves = np.array(transports(chart))
    heads = np.arange(1, size, 2)
    edges = layout(rows)
    domains = {key:np.ones((size, size), dtype=bool) for key in [(),*[edge[1] for edge in edges]]}
    actors = {after:np.ones(len(chart), dtype=bool) for _,after,_ in edges}

    def edge_support(before, after, card):
        old, new = domains[before], domains[after]
        enabled = np.flatnonzero(actors[after] & old[card, heads])
        paths = old[:,None,:] & new[:,moves[enabled]]
        read_slots = heads[enabled]
        definite = paths[card, np.arange(len(enabled)), read_slots].copy()
        paths[:, np.arange(len(enabled)), read_slots] = False
        paths[card,:,:] = False
        paths[card,np.arange(len(enabled)),read_slots] = definite
        viable = paths.any(axis=2).all(axis=0)
        enabled = enabled[viable]
        paths = paths[:,viable,:]
        actors[after][:] = False
        actors[after][enabled] = True
        if len(enabled) == 0:
            return False
        old &= paths.any(axis=1)
        positions = np.argsort(moves[enabled], axis=1)
        new &= np.take_along_axis(paths, positions[None,:,:], axis=2).any(axis=1)
        return True

    def occupancy():
        for domain in domains.values():
            counts = domain.sum(axis=1)
            if not counts.all():
                return False
            fixed = counts == 1
            occupied = domain[fixed].sum(axis=0)
            if occupied.max() > 1:
                return False
            domain[np.ix_(~fixed, occupied == 1)] = False
            if not domain.any(axis=1).all() or not domain.any(axis=0).all():
                return False
        return True

    def counts():
        return [sum(int(v.sum()) for v in collection.values()) for collection in (domains,actors)]

    history = [counts()]
    for iteration in range(rounds):
        for order in (edges, reversed(edges)):
            if not all(edge_support(*edge) for edge in order) or not occupancy():
                return None, None, history
        history.append(counts())
        if history[-1] == history[-2]:
            break
    return domains,actors,history


def check_witness(rows, chart, deck, domains, actors):
    moves = transports(chart)
    count = 0
    for row in rows:
        current, path = list(deck), ()
        assert all(domains[path][card,slot] for slot,card in enumerate(current))
        for card in row:
            head = current.index(card)
            assert head % 2 == 1
            actor = (head-1)//2
            path += (card,)
            assert actors[path][actor]
            after = [None]*len(current)
            for slot,label in enumerate(current):
                after[moves[actor][slot]] = label
            assert all(domains[path][label,slot] for slot,label in enumerate(after))
            current = after
            count += len(current)
    return count


def tiny():
    import random

    rng = random.Random(1202001)
    sizes = []
    for chart in ([0,1], [0,0]):
        moves = transports(chart)
        roots = list(itertools.permutations(range(5)))
        for trial in range(10):
            root = rng.choice(roots)
            shared = rng.choices(range(2), k=2)
            rows = [encode(shared+[j]+rng.choices(range(2), k=4), root, moves) for j in range(2)]
            if trial % 2:
                rows[1][-2] = rng.randrange(5)
            survivors = [key for key in roots if all(len(read(r,key,moves)[0]) == len(r) for r in rows)]
            domains,actors,_ = propagate(rows, chart)
            assert not survivors or domains is not None
            for key in survivors:
                check_witness(rows, chart, key, domains, actors)
            sizes.append(len(survivors))
    assert min(sizes) == 0 and max(sizes) > 0
    return sizes


def main():
    raw = CORPUS.read_bytes()
    full = json.loads(raw)['full']
    assert sum(map(len,full.values())) == 1036
    inputs = {f:(PRIOR/f).read_bytes() for f in ('result.json','centre.json','marked.json','guided.json','run.py')}
    first, centre, marked, guided = [json.loads(inputs[f]) for f in list(inputs)[:4]]
    assert all(r['corpus_sha256'] == sha(raw) for r in (first, centre, marked, guided))
    assert first['code_sha256'] == sha(inputs['run.py'])
    assert guided['sources'] == {name:sha(inputs[name]) for name in ('result.json','centre.json','marked.json')}
    chart = first['chart']
    rows = [full[name][1:] for name in NAMES]
    related,known = plant(rows,chart,1201001)
    assert known == first['plant']
    datasets = dict(plant=related,eyes=rows)
    result = dict(corpus_sha256=sha(raw), inputs={f:sha(v) for f,v in inputs.items()},
                  code={p.name:sha(p.read_bytes()) for p in (Path(__file__),HERE/'exact.py')},
                  tiny_survivors=tiny(), propagation={}, exact=[])
    dest = HERE/'result.json'

    def save():
        tmp = dest.with_suffix('.tmp')
        tmp.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        tmp.replace(dest)

    domains_by_kind = {}
    for tag, dataset in datasets.items():
        start = time.perf_counter()
        domains,actors,history = propagate(dataset,chart)
        record = dict(seconds=time.perf_counter()-start, history=history, feasible=domains is not None)
        if tag == 'plant':
            assert domains is not None
            record['physical_position_checks'] = check_witness(dataset,chart,known['deck'],domains,actors)
        result['propagation'][tag] = record
        print(tag,record,flush=True)
        save()
        if domains is None:
            return
        domains_by_kind[tag] = (domains, actors)
    hints = {c['kind']:c['deck'] for receipt in (first,centre,guided) for c in receipt['cases'] if 'deck' in c}
    for depth,budget in ((48,60),(56,90)):
        for tag,dataset in datasets.items():
            ident = f'{tag}_{depth}'
            sample = [row[:depth] for row in dataset]
            domains, actors = domains_by_kind[tag]
            case = solve_centre(sample,chart,24,budget,16,HERE/(ident+'.log'),hints[tag],
                                support=marked['cases'][tag],domains=domains,actors=actors)
            case.update(kind=tag,depth=depth,budget=budget,label=ident,prefix_sha256=sha(json.dumps(sample).encode()))
            if 'deck' in case:
                hints[tag] = case['deck']
                lengths = [len(read(row,case['deck'],transports(chart))[0]) for row in dataset]
                case['first_unreadable_raw'] = [n+1 if n<len(row) else None for n,row in zip(lengths,dataset)]
            result['exact'].append(case)
            print(ident,case['status'],case['seconds'],case.get('first_unreadable_raw'),flush=True)
            save()
            if 'deck' not in case:
                return


if __name__ == '__main__':
    main()
