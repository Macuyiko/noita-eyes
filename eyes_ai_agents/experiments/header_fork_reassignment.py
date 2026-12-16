"""Exact header reassignment control for the N1445 branch observation."""
import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def possible(h, k, fixed, x, y):
    # A common body read requires undoing the two header swaps to the same z.
    # An equal prefix cell must be fixed by both swaps: distinct swaps cannot
    # move it to the same label (the reciprocal two-cycle is forbidden).
    if h in fixed or k in fixed:
        return False
    free = set(range(83)) - fixed
    for z in free:
        def choices(head, value):
            if value == head:
                return {z} if z != head else set()
            if z == head:
                return {value}
            return free - {head, value} if z == value else set()
        for p in choices(h, x) & free:
            for q in choices(k, y) & free:
                if p != q and (p, q) != (k, h):
                    return True
    return False


def main():
    source = HERE.parent / 'data/corpus.json'
    data = json.loads(source.read_bytes())
    panels = [data['full'][s] for s in data['names']]
    heads = [p[0] for p in panels]
    pairs = list(itertools.combinations(range(9), 2))
    hits = []
    actual = []
    for a,b in pairs:
        left,right = panels[a],panels[b]
        t = next(i for i in range(1,min(len(left),len(right))) if left[i]!=right[i])
        fixed = set(left[1:t])
        allowed = {(i,j) for i,j in itertools.permutations(range(9),2)
                   if possible(heads[i],heads[j],fixed,left[t],right[t])}
        if allowed:
            hits.append((a,b,t,allowed))
        if (a,b) in allowed:
            actual.append((data['names'][a],data['names'][b],t))
    ref = HERE/'naugam_header_fork_bound.json'
    assert [tuple([r['a'],r['b'],r['literal_end']]) for r in json.loads(ref.read_bytes())['results']
            if r['end']>r['literal_end']] == actual
    assert possible(1,2,{8},1,3) and not possible(1,2,{8},3,4)
    hist = {}
    groups = [(0,1,2),(3,4,5),(6,7,8)]
    for name, assignments in [
        ('all',itertools.permutations(range(9))),
        ('within_triples',(sum(parts,()) for parts in itertools.product(
                          *(itertools.permutations(g) for g in groups))))]:
        summary = Counter()
        for assignment in assignments:
            depths = [t for a,b,t,allowed in hits if (assignment[a],assignment[b]) in allowed]
            summary['assignments'] += 1
            summary['any'] += bool(depths)
            summary['any_at_least_raw21'] += any(t>=21 for t in depths)
            summary['exactly_one'] += len(depths)==1
        hist[name] = dict(summary)
    return dict(observed=actual,controls=hist,coordinates=data['coordinates'],
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                        [source,ref,Path(__file__)]})


if __name__ == '__main__':
    print(json.dumps(main(),indent=2))
