"""Exact free class-two exponent-five action extension. No cipher fitting."""
import time
from collections import deque
from itertools import combinations

ZERO = (0,) * 6
PAIRS = ((0, 1), (0, 2), (1, 2))
GEN = tuple(tuple(int(k == j) for k in range(6)) for j in range(3))


def mul(a, b):
    return tuple((a[k] + b[k]) % 5 for k in range(3)) + tuple(
        (a[3+k] + b[3+k] + a[i]*b[j]) % 5 for k, (i, j) in enumerate(PAIRS))


def inv(a):
    return tuple(-a[k] % 5 for k in range(3)) + tuple(
        (-a[3+k] + a[i]*a[j]) % 5 for k, (i, j) in enumerate(PAIRS))


def word(w):
    v = ZERO
    for t in w:
        v = mul(v, GEN[t-1] if t > 0 else inv(GEN[-t-1]))
    return v


def analyze(nodes, edges):
    deadline = time.monotonic() + 120
    adj = {v: [] for v in nodes}
    for k, e in enumerate(edges):
        u, v, j = e['u'], e['v'], e['generator']
        assert u in adj and v in adj and 0 <= j < 3
        adj[u].append((v, j+1))
        adj[v].append((u, -j-1))
    seen, components, collisions, certificate = set(), [], [], None
    for root in sorted(nodes):
        if root in seen:
            continue
        paths, q, queue = {root: []}, {root: ZERO}, deque([root])
        while queue:
            u = queue.popleft()
            for v, token in adj[u]:
                if v not in paths:
                    paths[v] = paths[u] + [token]
                    q[v] = mul(q[u], word([token]))
                    queue.append(v)
        vertices = sorted(paths)
        seen.update(vertices)
        loop_values, loops = set(), []
        for k, e in enumerate(edges):
            if e['u'] not in paths:
                continue
            w = paths[e['u']] + [e['generator']+1] + [-t for t in reversed(paths[e['v']])]
            value = word(w)
            if value != ZERO and value not in loop_values:
                loop_values.add(value)
                loops.append({'edge': k, 'word': w, 'value': value})
        steps = [(a['value'], i+1) for i, a in enumerate(loops)]
        steps += [(inv(a['value']), -i-1) for i, a in enumerate(loops)]
        subgroup, pending = {ZERO: None}, deque([ZERO])
        while pending:
            a = pending.popleft()
            for b, token in steps:
                c = mul(a, b)
                if c not in subgroup:
                    subgroup[c] = (a, token)
                    pending.append(c)
            if time.monotonic() > deadline:
                return {'status': 'UNKNOWN', 'reason': '120-second analysis deadline'}
        local = []
        for u, v in combinations(vertices, 2):
            target = mul(q[u], inv(q[v]))
            if target in subgroup:
                collisions.append([u, v])
                local.append([u, v])
                if certificate is None:
                    products, at = [], target
                    while subgroup[at] is not None:
                        at, token = subgroup[at]
                        products.append(token)
                    certificate = {'pair': [u, v], 'paths': {str(k): paths[k] for k in vertices},
                                   'loops': loops, 'product': list(reversed(products)), 'target': target}
        components.append({'vertices': vertices, 'subgroup_order': len(subgroup),
                           'coset_action_size': 15625 // len(subgroup),
                           'loop_generators': len(loops), 'collision_pairs': local})
    return {'status': 'EXCLUDED' if collisions else 'COMPATIBLE',
            'components': components, 'collision_pairs': sorted(collisions), 'certificate': certificate}
