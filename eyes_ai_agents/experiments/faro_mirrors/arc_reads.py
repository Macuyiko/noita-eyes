"""Check occupancy of the last slots of a deterministic arc before the swap."""
import hashlib
import json
import random
from pathlib import Path


def domains(rows, n, length, width):
    seen = [set() for _ in range(n)]
    for row in rows:
        for t, c in enumerate(row[:length]):
            seen[c].add(t)
    return [[sum(1 << (x-t) for t in times if t <= x) for times in seen]
            for x in range(length-width, length)]


def search(masks, cap):
    choices = [sum(1 << c for c, m in enumerate(slot) if not m & (m << 1))
               for slot in masks]
    cache = {}
    nodes = 0
    solution = {}

    def visit(left):
        nonlocal nodes
        if not left:
            return True
        i = min(left, key=lambda j: left[j].bit_count())
        options = left[i]
        while options:
            nodes += 1
            if nodes > cap:
                raise TimeoutError
            bit = options & -options
            options -= bit
            c = bit.bit_length()-1
            forbidden = (masks[i][c] << 1) | (masks[i][c] >> 1)
            remaining = {}
            for j, group in left.items():
                if j == i:
                    continue
                key = i,c,j
                if key not in cache:
                    cache[key] = sum(1 << d for d, m in enumerate(masks[j])
                                     if d != c and not forbidden & m)
                remaining[j] = group & cache[key]
                if not remaining[j]:
                    break
            else:
                if visit(remaining):
                    solution[i] = c
                    return True
        return False

    try:
        answer = visit(dict(enumerate(choices)))
    except TimeoutError:
        answer = None
    if answer:
        used = 0
        assert len(set(solution.values())) == len(masks)
        for i,c in solution.items():
            used |= masks[i][c]
        assert not used & (used << 1)
    return dict(feasible=answer, nodes=nodes, assignment=[solution[i] for i in sorted(solution)])


if __name__ == '__main__':
    path = Path(__file__).resolve().parents[2]/'data/corpus.json'
    rows = list(json.loads(path.read_text())['full'].values())
    rng = random.Random(1380)
    deck = rng.sample(range(83),83)
    planted = []
    for panel in rows:
        state = deck.copy()
        out = []
        for _ in panel:
            h = rng.randrange(41)*2
            out.append(state[h])
            if h % 4 == 0 and h != 2:
                state[0],state[2] = state[2],state[0]
            state = state[1:]+state[:1]
        assert all(a != b for a,b in zip(out,out[1:]))
        planted.append(out)
    masks = domains(planted,83,81,81)
    forced = 0
    for x,slot in enumerate(masks):
        forced |= slot[deck[x+2]]
    assert not forced & (forced << 1)
    assert search(masks[-4:],100000)['feasible']
    reports = {}
    for start in (0,1):
        part = [row[start:] for row in rows]
        for length in (81,72,64,56,48,42):
            masks = domains(part,83,length,length)
            for width in (4,8,16,length):
                result = search(masks[-width:],100000)
                reports[f'{start}/{length}/{width}'] = result
                if result['feasible'] is False:
                    break
    digest = lambda b: hashlib.sha256(b).hexdigest()
    report = dict(results=reports, corpus=digest(path.read_bytes()),
                  script=digest(Path(__file__).read_bytes()), plant=digest(bytes(deck)),
                  coordinates='zero-based, header-inclusive, elapsed from raw0 or raw1; keys start/arc length/suffix width')
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=2))
    print(reports)
