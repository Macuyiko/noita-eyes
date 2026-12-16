"""Independent formula inventory and finite closure audit, no producer import."""
from collections import Counter
from functools import lru_cache
import hashlib
import json
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def shape(part):
    lengths = Counter()
    for k, r in enumerate(part):
        lengths[r] += r - 1
        for s in part[:k]:
            lengths[math.lcm(r,s)] += 2 * math.gcd(r,s)
    return tuple(sorted((k,v) for k,v in lengths.items() if v))


def components(m):
    incoming = {v:k for k,v in m.items()}
    left, closed, paths = set(m) | set(incoming), Counter(), []
    while left:
        x = min(left)
        back = {x}
        while x in incoming and incoming[x] not in back:
            x = incoming[x]
            back.add(x)
        start, visited = x, set()
        while x not in visited:
            visited.add(x)
            if x not in m:
                break
            x = m[x]
        if x in m and m[x] in visited:
            closed[len(visited)] += 1
        else:
            paths.append(len(visited))
        left -= visited
    return closed, paths


def fits(m, host):
    closed, paths = components(m)
    counts = Counter(dict(host))
    counts.subtract(closed)
    if any(v < 0 for v in counts.values()):
        return False
    bins = tuple(sorted(counts.elements()))
    @lru_cache(None)
    def assign(index, remaining):
        if index == len(paths):
            return True
        used = set()
        for j, capacity in enumerate(remaining):
            if capacity in used or capacity < paths[index]:
                continue
            used.add(capacity)
            rest = list(remaining)
            rest[j] -= paths[index]
            if assign(index+1, tuple(sorted(rest))):
                return True
        return False
    return assign(0,bins)


def check(maps, labels, result, shapes):
    assert result['status'] in ('NO_OBSTRUCTION_EXHAUSTED','NO_OBSTRUCTION_BOUNDED')
    ops = maps + [{v:k for k,v in m.items()} for m in maps]
    initial = tuple((x,x) for x in sorted(labels))
    seen = {(initial,-1)}
    depths = {(initial,-1):0}
    entries = result['states']
    for record in entries:
        mapping = dict(record['mapping'])
        replay = {}
        for x in labels:
            y = x
            for letter in record['word']:
                if y not in ops[letter]:
                    break
                y = ops[letter][y]
            else:
                replay[x] = y
        assert replay == mapping
        key = (tuple(sorted(mapping.items())),record['last'])
        assert key not in seen
        seen.add(key)
        depths[key] = len(record['word'])
        assert len(mapping) >= 5 and len(record['word']) <= 8
        assert any(fits(mapping,s) for s in shapes)
    # Independently check that EVERY allowed outgoing transition is already
    # represented. No omitted min>=5 state can arise at any larger depth.
    for mapping,last in seen:
        if depths[mapping,last] == 8:
            continue
        for letter,op in enumerate(ops):
            if last >= 0 and letter == (last+4)%8:
                continue
            new = tuple((x,op[y]) for x,y in mapping if y in op)
            if len(new) >= 5:
                assert (new,letter) in seen
    assert (max(depths.values()) < 8) == (result['status'] == 'NO_OBSTRUCTION_EXHAUSTED')
    return len(entries)


def main():
    r = json.loads((HERE/'result.json').read_text())
    for name, expected in r['hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == expected
    assert len(r['inventory']) == 30
    shapes = []
    for row in r['inventory']:
        s = shape(row['card_cycles'])
        assert s == tuple(map(tuple,row['pair_cycles']))
        assert sum(k*v for k,v in s) == 72
        shapes.append(s)
    corpus = json.loads((ROOT/'data/corpus.json').read_text())['full']
    windows = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
               ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
    raw = []
    for name,start,end,other,offset in windows:
        m = {}
        for p in range(start,end):
            x,y = corpus[name][p],corpus[other][offset+p-start]
            assert x not in m or m[x] == y
            m[x] = y
        raw.append(m)
    main = set(r['main'])
    assert len(main) == 68
    for m in raw:
        assert all((x in main) == (y in main) for x,y in m.items())
    actual = [{x:y for x,y in m.items() if x in main} for m in raw]
    assert actual == [{int(k):v for k,v in m.items()} for m in r['actual_maps']]
    # Connectivity certifies that main cannot split between invariant classes.
    reached = {min(main)}
    while True:
        new = reached | {y for m in raw for x,y in m.items() if x in reached}
        new |= {x for m in raw for x,y in m.items() if y in reached}
        if new == reached:
            break
        reached = new
    assert reached == main
    actual_count = check(actual,main,r['actual'],shapes)
    control_count = 0
    rng = random.Random(690000)
    pair_labels = [(a,b) for a in range(9) for b in range(9) if a != b]
    pair_index = {p:k for k,p in enumerate(pair_labels)}
    for c in r['controls']:
        maps = [{int(k):v for k,v in m.items()} for m in c['maps']]
        chart = rng.sample(range(72),72)
        regenerated = []
        for size in (26,29,27,13):
            permutation = rng.sample(range(9),9)
            domain = rng.sample(range(72),size)
            regenerated.append({chart[x]:chart[pair_index[permutation[pair_labels[x][0]],
                                                           permutation[pair_labels[x][1]]]]
                                for x in domain})
        assert maps == regenerated
        control_count += check(maps,range(72),c['fit'],shapes)
    negative = dict(enumerate([1,0]+list(range(2,72))))
    assert not any(fits(negative,s) for s in shapes)
    result = {'status':'PASS','actual_closure_states':actual_count,
              'control_closure_states':control_count,'inventory_types':len(shapes),
              'result_sha256':hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
              'auditor_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (HERE/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
