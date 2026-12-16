"""N71 finite exact transition completion, not additive-key recovery."""
from collections import deque


def edges_from_raw(raw, reset=0):
    first = {}
    for name, row in raw.items():
        previous = reset
        for t, current in enumerate(row):
            first.setdefault((previous, current), {'edge': [previous, current], 'cell': [name, t],
                                                  'predecessor_position': t - 1 if t else None, 'reset': t == 0})
            previous = current
    return [first[edge] for edge in sorted(first)]


def factor(edges, n, cap):
    remaining = set(edges)
    output = []
    for _ in range(cap):
        owner = [-1] * n
        adjacency = [[v for v in range(n) if (u, v) in remaining] for u in range(n)]
        def augment(u, seen):
            for v in adjacency[u]:
                if v not in seen:
                    seen.add(v)
                    if owner[v] == -1 or augment(owner[v], seen):
                        owner[v] = u
                        return True
            return False
        assert all(augment(u, set()) for u in range(n)), 'regular graph missing perfect matching'
        permutation = [0] * n
        for v, u in enumerate(owner):
            permutation[u] = v
        output.append(permutation)
        remaining.difference_update(enumerate(permutation))
    assert not remaining
    return output


def decide(edges, n, cap):
    edges = set(map(tuple, edges))
    assert 1 <= cap < n and all(0 <= u < n and 0 <= v < n for u, v in edges)
    out = {'n': n, 'cap': cap, 'edge_count': len(edges), 'added_edges': None, 'permutations': None,
           'required_flow': None, 'flow_value': None, 'cut': None}
    for u, v in sorted(edges):
        if u == v:
            return out | {'status': 'EXCLUDED_OBSERVED_SELF_LOOP', 'loop': u}
    outgoing = [[v for v in range(n) if (u, v) in edges] for u in range(n)]
    incoming = [[u for u in range(n) if (u, v) in edges] for v in range(n)]
    for direction, adjacency in (('out', outgoing), ('in', incoming)):
        for vertex, neighbors in enumerate(adjacency):
            if len(neighbors) > cap:
                return out | {'status': 'EXCLUDED_OBSERVED_DEGREE', 'direction': direction,
                              'vertex': vertex, 'neighbors': neighbors}
    rows, columns = [cap - len(vs) for vs in outgoing], [cap - len(us) for us in incoming]
    required = sum(rows)
    source, sink = 2 * n, 2 * n + 1
    graph = [[] for _ in range(2 * n + 2)]
    def add(u, v, capacity):
        index = len(graph[u])
        graph[u].append([v, len(graph[v]), capacity])
        graph[v].append([u, index, 0])
        return index
    for u in range(n):
        add(source, u, rows[u])
    links = []
    for u in range(n):
        for v in range(n):
            if u != v and (u, v) not in edges:
                links.append((u, v, add(u, n + v, 1)))
    for v in range(n):
        add(n + v, sink, columns[v])
    flow = 0
    while True:
        level, queue = [-1] * len(graph), deque([source])
        level[source] = 0
        while queue:
            u = queue.popleft()
            for v, _, capacity in graph[u]:
                if capacity and level[v] < 0:
                    level[v] = level[u] + 1
                    queue.append(v)
        if level[sink] < 0:
            break
        cursor = [0] * len(graph)
        def send(u, amount):
            if u == sink:
                return amount
            while cursor[u] < len(graph[u]):
                edge = graph[u][cursor[u]]
                v, reverse, capacity = edge
                if capacity and level[v] == level[u] + 1:
                    pushed = send(v, min(amount, capacity))
                    if pushed:
                        edge[2] -= pushed
                        graph[v][reverse][2] += pushed
                        return pushed
                cursor[u] += 1
            return 0
        while True:
            pushed = send(source, required - flow)
            if not pushed:
                break
            flow += pushed
    added = [(u, v) for u, v, index in links if graph[u][index][2] == 0]
    out.update(required_flow=required, flow_value=flow, added_edges=[list(edge) for edge in added])
    if flow < required:
        left = [u for u in range(n) if level[u] >= 0]
        right = [v for v in range(n) if level[n + v] >= 0]
        capacity = sum(rows[u] for u in range(n) if u not in left)
        capacity += sum(1 for u in left for v in range(n) if v not in right and u != v and (u, v) not in edges)
        capacity += sum(columns[v] for v in right)
        assert capacity == flow < required
        return out | {'status': 'EXCLUDED_REGULAR_COMPLETION_CUT', 'cut': {'left': left, 'right': right, 'capacity': capacity}}
    out['permutations'] = factor(edges | set(added), n, cap)
    out['status'] = 'SAT_NONCOMMUTING_RELAXATION_NOT_ADDITIVE_KEY'
    return out
