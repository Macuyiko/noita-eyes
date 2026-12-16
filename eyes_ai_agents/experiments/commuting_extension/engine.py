"""Exact integer cycle-lattice obstruction; no alphabet-size restriction."""
from collections import deque
from itertools import combinations


def bezout(a, b):
    old_r, r, old_s, s, old_t, t = a, b, 1, 0, 0, 1
    while r:
        q = old_r // r
        old_r, r, old_s, s, old_t, t = r, old_r - q * r, s, old_s - q * s, t, old_t - q * t
    if old_r < 0:
        return -old_r, -old_s, -old_t
    return old_r, old_s, old_t


def basis(vectors):
    rows = [v[:] for v in vectors]
    transforms = [[int(i == j) for j in range(len(rows))] for i in range(len(rows))]
    pivot = 0
    for col in range(3):
        candidates = [i for i in range(pivot, len(rows)) if rows[i][col]]
        if not candidates:
            continue
        index = candidates[0]
        rows[pivot], rows[index] = rows[index], rows[pivot]
        transforms[pivot], transforms[index] = transforms[index], transforms[pivot]
        for i in range(pivot + 1, len(rows)):
            if not rows[i][col]:
                continue
            a, b = rows[pivot][col], rows[i][col]
            g, s, t = bezout(a, b)
            x, y, tx, ty = rows[pivot][:], rows[i][:], transforms[pivot][:], transforms[i][:]
            rows[pivot] = [s * p + t * q for p, q in zip(x, y)]
            rows[i] = [-(b // g) * p + (a // g) * q for p, q in zip(x, y)]
            transforms[pivot] = [s * p + t * q for p, q in zip(tx, ty)]
            transforms[i] = [-(b // g) * p + (a // g) * q for p, q in zip(tx, ty)]
        if rows[pivot][col] < 0:
            rows[pivot] = [-x for x in rows[pivot]]
            transforms[pivot] = [-x for x in transforms[pivot]]
        for i in range(pivot):
            q = rows[i][col] // rows[pivot][col]
            rows[i] = [x - q * y for x, y in zip(rows[i], rows[pivot])]
            transforms[i] = [x - q * y for x, y in zip(transforms[i], transforms[pivot])]
        pivot += 1
    assert all(not any(row) for row in rows[pivot:])
    return rows[:pivot], transforms[:pivot]


def membership(vector, rows, transforms):
    remainder = vector[:]
    coefficients = [0] * (len(transforms[0]) if transforms else 0)
    for row, transform in zip(rows, transforms):
        pivot = next(i for i, x in enumerate(row) if x)
        if remainder[pivot] % row[pivot]:
            return None
        q = remainder[pivot] // row[pivot]
        remainder = [x - q * y for x, y in zip(remainder, row)]
        coefficients = [x + q * y for x, y in zip(coefficients, transform)]
    return coefficients if not any(remainder) else None


def add_path(target, path, factor=1):
    for edge, sign in path:
        target[edge] = target.get(edge, 0) + factor * sign
        if target[edge] == 0:
            del target[edge]


def analyze(nodes, edges):
    assert len(nodes) == len(set(nodes))
    adjacency = {v: [] for v in nodes}
    for i, edge in enumerate(edges):
        a, b, j = edge['u'], edge['v'], edge['generator']
        assert a in adjacency and b in adjacency and 0 <= j < 3
        adjacency[a].append((b, i, 1))
        adjacency[b].append((a, i, -1))
    components, remaining = [], set(nodes)
    for root in sorted(nodes):
        if root not in remaining:
            continue
        potentials, paths = {root: [0, 0, 0]}, {root: []}
        queue = deque([root])
        remaining.remove(root)
        while queue:
            u = queue.popleft()
            for v, index, sign in sorted(adjacency[u]):
                if v in potentials:
                    continue
                value = potentials[u][:]
                value[edges[index]['generator']] += sign
                potentials[v] = value
                paths[v] = paths[u] + [(index, sign)]
                remaining.remove(v)
                queue.append(v)
        vertices = sorted(potentials)
        cycle_vectors, cycle_edges = [], []
        for index, edge in enumerate(edges):
            if edge['u'] not in potentials:
                continue
            u, v, j = edge['u'], edge['v'], edge['generator']
            vector = [a - b + int(k == j) for k, (a, b) in enumerate(zip(potentials[u], potentials[v]))]
            if not any(vector) or vector in cycle_vectors:
                continue
            combination = {}
            add_path(combination, paths[u])
            add_path(combination, [(index, 1)])
            add_path(combination, paths[v], -1)
            cycle_vectors.append(vector)
            cycle_edges.append(sorted(combination.items()))
        rows, transforms = basis(cycle_vectors)
        collisions, certificate = [], None
        for u, v in combinations(vertices, 2):
            delta = [a - b for a, b in zip(potentials[u], potentials[v])]
            coefficients = membership(delta, rows, transforms)
            if coefficients is None:
                continue
            collisions.append([u, v])
            if certificate is None:
                combination = {}
                add_path(combination, paths[u])
                add_path(combination, paths[v], -1)
                for factor, cycle in zip(coefficients, cycle_edges):
                    add_path(combination, cycle, -factor)
                certificate = {'pair': [u, v], 'edge_coefficients': sorted(combination.items())}
        components.append({'vertices': vertices, 'potentials': [[v, potentials[v]] for v in vertices],
                           'paths': [[v, paths[v]] for v in vertices], 'cycles': cycle_vectors,
                           'cycle_edges': cycle_edges, 'basis': rows, 'basis_combinations': transforms,
                           'forced_pairs': collisions, 'certificate': certificate})
    return {'status': 'EXCLUDED_COMMUTING_EXTENSION' if any(c['forced_pairs'] for c in components)
            else 'ABSTRACT_FINITE_COMMUTING_EXTENSION_EXISTS_NOT_KEY', 'components': components,
            'nodes': len(nodes), 'source_edges': len(edges),
            'forced_pairs': sorted(pair for c in components for pair in c['forced_pairs'])}
