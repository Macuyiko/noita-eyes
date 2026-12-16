from collections import deque
import hashlib
import itertools
import json
from pathlib import Path
import random
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT/'experiments/uniform81_blocks'


def orders(blocks,signs):
    return [sorted(b) if not s else [sorted(b)[0],sorted(b)[2],sorted(b)[1]]
            for b,s in zip(blocks[:-1],signs,strict=True)]


def rotation_exists(blocks,maps,quotients,signs):
    oriented = orders(blocks,signs)
    return all(any(all(y == oriented[q[b]][(oriented[b].index(x)+d)%3]
                       for x,y in m.items() if x in blocks[b]) for d in range(3))
               for m,q in zip(maps,quotients,strict=True) for b in range(len(blocks)-1))


def analyze(blocks,maps,quotients):
    blocks = [sorted(b) for b in blocks]
    count = len(blocks)-1
    constraints = []
    for j,(m,q) in enumerate(zip(maps,quotients,strict=True)):
        assert sorted(q[:-1]) == list(range(count)) and q[-1] == count
        for b in range(count):
            source,target = blocks[b],blocks[q[b]]
            known = {x:m[x] for x in source if x in m}
            assert len(set(known.values())) == len(known) and set(known.values()) <= set(target)
            if len(known) < 2:
                continue
            completion = dict(known)
            free_source = [x for x in source if x not in known]
            free_target = [y for y in target if y not in known.values()]
            completion.update(zip(free_source,free_target))
            p = [target.index(completion[x]) for x in source]
            parity = sum(p[a] > p[b] for a,b in itertools.combinations(range(3),2))%2
            constraints.append({'operator':j,'source':b,'target':q[b],'parity':parity,
                                'known':list(map(list,known.items())),'local_permutation':p})
    adjacency = [[] for _ in range(count)]
    for j,e in enumerate(constraints):
        adjacency[e['source']].append((e['target'],j))
        adjacency[e['target']].append((e['source'],j))
    signs,parent = [None]*count,[None]*count
    components = 0
    def path(x):
        output = []
        while parent[x] is not None:
            x,j = parent[x]
            output.append(j)
        return output
    for root in range(count):
        if signs[root] is not None:
            continue
        components += 1
        signs[root] = 0
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v,j in adjacency[u]:
                expected = signs[u]^constraints[j]['parity']
                if signs[v] is None:
                    signs[v] = expected; parent[v] = u,j; queue.append(v)
                elif signs[v] != expected:
                    cycle = path(u)+path(v)+[j]
                    return {'status':'ORIENTATION_CONTRADICTION','constraints':constraints,
                            'odd_xor_cycle':cycle,'components_started':components}
    assert rotation_exists(blocks,maps,quotients,signs)
    oriented = orders(blocks,signs)
    total = sum(map(len,blocks))
    successor = list(range(total))
    for block in oriented:
        for i,x in enumerate(block):
            successor[x] = block[(i+1)%3]
    permutations,rotations = [],[]
    for m,q in zip(maps,quotients,strict=True):
        p = [-1]*total
        shifts = []
        for b,source in enumerate(oriented):
            target = oriented[q[b]]
            shift = next(d for d in range(3) if all(y == target[(source.index(x)+d)%3]
                                                    for x,y in m.items() if x in source))
            shifts.append(shift)
            for k,x in enumerate(source):
                p[x] = target[(k+shift)%3]
        aux = blocks[-1]
        for images in itertools.permutations(aux):
            if all(x not in m or m[x] == y for x,y in zip(aux,images)):
                for x,y in zip(aux,images):
                    p[x] = y
                break
        assert sorted(p) == list(range(total)) and all(p[x] == y for x,y in m.items())
        assert all(successor[p[x]] == p[successor[x]] for x in range(total))
        permutations.append(p); rotations.append(shifts)
    return {'status':'ROTATION_COMPATIBLE','constraints':constraints,'signs':signs,
            'components':components,'successor':successor,'rotations':rotations,'permutations':permutations}


