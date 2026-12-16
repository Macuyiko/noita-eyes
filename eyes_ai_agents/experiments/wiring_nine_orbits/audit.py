import ast
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/eyes_bit_wiring"))
from fit import getmaps, graph

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def audit():
    sizes = [len(component[0]) for component in graph(getmaps())]
    threshold = max(sizes)
    counts = Counter()
    maxima = defaultdict(int)
    survivors = []
    for line in (HERE / "groups.txt").read_text().splitlines():
        width, order, gens, lengths = line.split("|")
        width, order = int(width), int(order)
        gens, lengths = ast.literal_eval(gens), ast.literal_eval(lengths)
        counts[width] += 1
        images = [[sum(((v >> j) & 1) << target for j, target in enumerate(g)) for v in range(1 << width)] for g in gens]
        free = set(range(1 << width))
        orbits = []
        while free:
            queue = [free.pop()]
            for v in queue:
                for image in images:
                    w = image[v]
                    if w in free:
                        free.remove(w)
                        queue.append(w)
            orbits.append(queue)
        assert sorted(map(len, orbits)) == lengths
        for k in set(lengths):
            rest = lengths.copy()
            rest.remove(k)
            attainable = 1
            for s in rest:
                attainable |= attainable << s
            if k > 83 or not (attainable >> (83 - k)) & 1:
                continue
            maxima[width] = max(maxima[width], k)
            if k >= threshold:
                survivors.append(dict(width=width,index=counts[width],order=order,size=k))
    assert counts == {8: 296, 9: 554} and maxima[8] == 48
    return dict(components=sizes,classes=counts,maxima=maxima,survivors=survivors,
                coordinates='zero-based, header-inclusive, half-open',
                hashes={p.relative_to(ROOT).as_posix():digest(p) for p in [ROOT/'data/corpus.json',HERE/'groups.txt',HERE/'screen.g',ROOT/'experiments/eyes_bit_wiring/fit.py']})
if __name__ == '__main__':
    result = audit()
    (HERE/'result.json').write_text(json.dumps(result,indent=2))
    print(result['maxima'], Counter(x['size'] for x in result['survivors']), Counter(x['order'] for x in result['survivors']))
