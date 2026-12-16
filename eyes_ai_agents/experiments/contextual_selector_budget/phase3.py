import heapq
import itertools
import random
from collections import Counter, defaultdict


def witness(raw_rows, tied, tries=2000):
    rows = raw_rows["full"]
    indexes = {name: i for i, name in enumerate(rows)}
    equations = [(3*rows[p][i], i, indexes[p], 3*rows[q][j], j, indexes[q])
                 for (p,i), (q,j) in tied]
    for seed in range(tries):
        choice = random.Random(seed)
        phase = [0]*9 if seed < 35 else [0]+[choice.randrange(3) for _ in range(8)]
        parent = list(range(249))

        def find(i):
            while i != parent[i]:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        for c, i, p, d, j, q in equations:
            parent[find(c+(i+phase[p])%3)] = find(d+(j+phase[q])%3)
        while True:
            meanings = [{find(3*c+t) for t in range(3)} for c in range(83)]
            choices = Counter(pair for types in meanings if len(types) == 3
                              for pair in itertools.combinations(sorted(types), 2))
            if not choices:
                break
            maximum = max(choices.values())
            a, b = choice.choice([pair for pair, hits in choices.items() if hits == maximum])
            parent[find(a)] = find(b)
        groups = defaultdict(list)
        for item in range(249):
            groups[find(item)].append(item)
        multi = []
        singletons = defaultdict(list)
        for group in groups.values():
            labels = {i//3 for i in group}
            if len(labels) >= 2:
                multi.append(group)
            else:
                singletons[min(labels)].append(group)
        available = [(-len(sets), c) for c, sets in singletons.items()]
        heapq.heapify(available)
        while len(available) >= 2:
            cnt_a, a = heapq.heappop(available)
            cnt_b, b = heapq.heappop(available)
            multi.append(singletons[a].pop()+singletons[b].pop())
            for count, c in ((cnt_a, a), (cnt_b, b)):
                if count < -1:
                    heapq.heappush(available, (count+1, c))
        if len(multi) < 37:
            continue
        for extra in itertools.chain(multi[37:], *singletons.values()):
            multi[0].extend(extra)
        tab = [-1]*249
        for color, group in enumerate(multi[:37]):
            for item in group:
                assert tab[item] == -1
                tab[item] = color
        assert min(tab) >= 0
        return dict(seed=seed, phase=phase, table=[tab[i:i+3] for i in range(0, 249, 3)])
    return None
