import hashlib
import itertools
import json
import random
import time
from collections import Counter, deque
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
           ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def partitions(n, low=1):
    if n == 0:
        yield ()
    for k in range(low, n + 1):
        for tail in partitions(n - k, k):
            yield (k,) + tail


def cycles(p):
    todo, lengths = set(range(len(p))), []
    while todo:
        start, length = min(todo), 0
        x = start
        while x in todo:
            todo.remove(x)
            length += 1
            x = p[x]
        assert x == start
        lengths.append(length)
    return tuple(sorted(Counter(lengths).items()))


def induced(p):
    pairs = list(itertools.permutations(range(len(p)), 2))
    index = {pair: k for k, pair in enumerate(pairs)}
    return [index[p[a], p[b]] for a, b in pairs]


def inventory(n):
    out = []
    for part in partitions(n):
        p, offset = [], 0
        for length in part:
            p.extend(offset + (k + 1) % length for k in range(length))
            offset += length
        out.append({'card_cycles': part, 'pair_cycles': cycles(induced(p))})
    return out


def signature(m):
    visited, closed, paths = set(), [], []
    for start in sorted(set(m) - set(m.values())):
        x, length = start, 1
        visited.add(x)
        while x in m:
            x = m[x]
            visited.add(x)
            length += 1
        paths.append(length)
    for start in sorted(set(m) - visited):
        if start in visited:
            continue
        x, length = start, 0
        while x not in visited:
            visited.add(x)
            length += 1
            x = m[x]
        assert x == start
        closed.append(length)
    return tuple(sorted(Counter(closed).items())), tuple(sorted(paths, reverse=True))


@lru_cache(None)
def pack(paths, bins):
    if not paths:
        return True
    if not bins or paths[0] > bins[0] or sum(paths) > sum(bins):
        return False
    tried = set()
    for j, capacity in enumerate(bins):
        if capacity < paths[0] or capacity in tried:
            continue
        tried.add(capacity)
        rest = list(bins)
        rest[j] -= paths[0]
        if pack(paths[1:], tuple(sorted((x for x in rest if x >= 2), reverse=True))):
            return True
    return False


def fits(sig, shape):
    counts = dict(shape)
    for length, count in sig[0]:
        if counts.get(length, 0) < count:
            return False
        counts[length] -= count
    bins = tuple(sorted((k for k, v in counts.items() for _ in range(v) if k >= 2), reverse=True))
    return pack(sig[1], bins)


def search(maps, labels, shapes):
    operations = maps + [{v:k for k,v in m.items()} for m in maps]
    initial = tuple((x,x) for x in sorted(labels))
    queue, seen, states = deque([(initial,-1,())]), {(initial,-1)}, []
    start = time.monotonic()
    @lru_cache(None)
    def compatible(sig):
        return any(fits(sig, shape) for shape in shapes)
    limited = 0
    while queue:
        if time.monotonic() - start > 30:
            return {'status':'UNKNOWN_TIME','states':states}
        mapping, last, word = queue.popleft()
        if len(word) == 8:
            limited += 1
            continue
        for j, op in enumerate(operations):
            if last >= 0 and j == (last + 4) % 8:
                continue
            new = tuple((x,op[y]) for x,y in mapping if y in op)
            if len(new) < 5 or (new,j) in seen:
                continue
            if len(seen) >= 50000:
                return {'status':'UNKNOWN_STATES','states':states}
            seen.add((new,j))
            entry = {'mapping':new,'last':j,'word':word+(j,)}
            states.append(entry)
            if not compatible(signature(dict(new))):
                return {'status':'CONTRADICTION','states':states,'witness':entry}
            queue.append((new,j,word+(j,)))
    return {'status':'NO_OBSTRUCTION_BOUNDED' if limited else 'NO_OBSTRUCTION_EXHAUSTED',
            'states':states,'depth_limit_states':limited}


def actual():
    corpus = json.loads((ROOT/'data/corpus.json').read_bytes())
    rows = corpus['full']
    assert sum(map(len, rows.values())) == 1036
    maps = []
    for name,start,end,other,offset in WINDOWS:
        edges = list(zip(rows[name][start:end], rows[other][offset:offset+end-start]))
        m = dict(edges)
        assert all(m[x] == y for x,y in edges) and len(set(m.values())) == len(m)
        maps.append(m)
    components, todo = [], set(range(83))
    while todo:
        component = {min(todo)}
        while True:
            enlarged = component | {y for m in maps for x,y in m.items() if x in component}
            enlarged |= {x for m in maps for x,y in m.items() if y in component}
            if enlarged == component:
                break
            component = enlarged
        components.append(sorted(component))
        todo -= component
    main = max(components, key=len)
    assert len(main) == 68
    return [{x:y for x,y in m.items() if x in main} for m in maps], main, components


def main():
    start = time.monotonic()
    inv = inventory(9)
    assert len(inv) == 30
    shapes = sorted({row['pair_cycles'] for row in inv})
    small = 0
    for edges in range(5):
        for closed in range(edges+1):
            for cs in partitions(closed):
                for ps in partitions(edges-closed):
                    sig = tuple(sorted(Counter(cs).items())), tuple(sorted((p+1 for p in ps), reverse=True))
                    assert any(fits(sig, s) for s in shapes)
                    small += 1
    tiny_shapes = {row['pair_cycles'] for row in inventory(3)}
    allowed = {cycles(induced(p)) for p in itertools.permutations(range(3))}
    assert allowed == tiny_shapes
    for p in itertools.permutations(range(6)):
        assert any(fits(signature(dict(enumerate(p))), s) for s in tiny_shapes) == (cycles(p) in allowed)
    rng = random.Random(690000)
    controls = []
    for seed in range(16):
        chart = rng.sample(range(72),72)
        maps = []
        for size in (26,29,27,13):
            p = induced(rng.sample(range(9),9))
            maps.append({chart[x]:chart[p[x]] for x in rng.sample(range(72),size)})
        fit = search(maps, range(72), shapes)
        assert fit['status'].startswith('NO_OBSTRUCTION')
        controls.append({'maps':maps,'fit':fit})
    negative = dict(enumerate([1,0]+list(range(2,72))))
    assert not any(fits(signature(negative), shape) for shape in shapes)
    maps, labels, components = actual()
    fit = search(maps, labels, shapes)
    result = {'inventory':inv,'small_signatures':small,'tiny_full_permutations':720,
              'controls':controls,'actual_maps':maps,'main':labels,'components':components,
              'actual':fit,'seconds':time.monotonic()-start,
              'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in (ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'run.py')}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'status':fit['status'],'states':len(fit['states']),
                      'small_signatures':small,'seconds':result['seconds'],
                      'control_states':[len(c['fit']['states']) for c in controls]}))
    if 'witness' in fit:
        print(json.dumps(fit['witness']))


if __name__ == '__main__':
    main()
