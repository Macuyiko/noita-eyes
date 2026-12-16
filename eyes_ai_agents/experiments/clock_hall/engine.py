"""N61 finite two-anchor necessary constraints; no full-cipher key recovery."""
import hashlib
import json


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N61|2026102961|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def bits(mask):
    result = []
    while mask:
        bit = mask & -mask
        result.append(bit.bit_length() - 1)
        mask ^= bit
    return result


def rotate(mask, d, n):
    d %= n
    return ((mask << d) | (mask >> (n - d))) & ((1 << n) - 1)


def prepare(raw, n, cap):
    columns = [sorted({row[t] for row in raw.values() if t < len(row)}) for t in range(max(map(len, raw.values())))]
    closed = [1 << c for c in range(n)]
    for column in columns:
        mask = sum(1 << c for c in column)
        for c in column:
            closed[c] |= mask
    degree = [mask.bit_count() - 1 for mask in closed]
    root = max(range(n), key=lambda c: (degree[c], -c))
    ball = sum(1 << x for x in range(n) if min(x, n - x) < cap)
    intersection = [(ball & rotate(ball, d, n)).bit_count() for d in range(n)]
    allowed = [[0] * n for _ in range(n)]
    for u in range(n):
        allowed[u][u] = 1
        for v in range(n):
            if u == v:
                continue
            common = (closed[u] & closed[v]).bit_count()
            for d in range(1, n):
                if (closed[u] >> v) & 1 and min(d, n - d) >= cap:
                    continue
                if common <= intersection[d]:
                    allowed[u][v] |= 1 << d
    windows = [rotate((1 << cap) - 1, start, n) for start in range(n)]
    cover = [0] * n
    for d in range(n):
        for window in windows:
            if window & 1 and window & (1 << d):
                cover[d] |= window
    joint = [0] * n
    for column in columns:
        if root in column:
            mask = sum(1 << c for c in column)
            for c in column:
                joint[c] |= mask
    return {'n': n, 'cap': cap, 'columns': columns, 'closed': closed, 'degrees': degree,
            'root': root, 'ball': ball, 'intersection': intersection, 'allowed': allowed,
            'cover': cover, 'joint_labels': joint, 'graph_sha256': digest([bits(mask) for mask in closed])}


def domains(prepared, other, distance):
    n, root = prepared['n'], prepared['root']
    result = [prepared['allowed'][root][x] & rotate(prepared['allowed'][other][x], distance, n) for x in range(n)]
    for x in bits(prepared['joint_labels'][other]):
        result[x] &= prepared['cover'][distance]
    return result


def matching(domain):
    n = len(domain)
    owner, assigned = [-1] * n, [-1] * n
    order = sorted(range(n), key=lambda x: (domain[x].bit_count(), x))
    visits = 0
    for start in order:
        seen_right = seen_left = 0
        def augment(x):
            nonlocal seen_right, seen_left, visits
            seen_left |= 1 << x
            while True:
                available = domain[x] & ~seen_right
                if not available:
                    return False
                bit = available & -available
                pos = bit.bit_length() - 1
                seen_right |= bit
                visits += 1
                if owner[pos] == -1 or augment(owner[pos]):
                    owner[pos], assigned[x] = x, pos
                    return True
        if not augment(start):
            return {'status': 'HALL_REJECT', 'variables': bits(seen_left),
                    'position_mask': seen_right, 'edge_visits': visits}
    return {'status': 'RELAXATION_MATCH', 'assignment': assigned, 'edge_visits': visits}


def true_gauge(q, root, other, n):
    delta = (q[other] - q[root]) % n
    reflected = delta > n // 2
    shifted = [((q[root] - x) if reflected else (x - q[root])) % n for x in q]
    return min(delta, n - delta), shifted


def assess(raw, n, cap, limit=4000, supplied_q=None):
    p = prepare(raw, n, cap)
    result = {'n': n, 'cap': cap, 'root': p['root'], 'degrees': p['degrees'],
              'graph_sha256': p['graph_sha256'], 'prefix_sha256': digest(raw),
              'matching_limit': limit, 'matching_calls': 0, 'edge_visits': 0, 'anchors': []}
    impossible = next((x for x in range(n) if p['closed'][x].bit_count() > p['ball'].bit_count()), None)
    if impossible is not None:
        result.update(status='EXCLUDED_DEGREE', degree_vertex=impossible)
        return result
    root = p['root']
    for other in range(n):
        if other == root:
            continue
        anchor = {'other': other, 'cases': [], 'surviving_distances': []}
        result['anchors'].append(anchor)
        true_distance, gauge = true_gauge(supplied_q, root, other, n) if supplied_q is not None else (None, None)
        for distance in range(1, n // 2 + 1):
            if not (p['allowed'][root][other] >> distance) & 1:
                assert distance != true_distance, 'Positive key pruned by static bound'
                anchor['cases'].append({'distance': distance, 'status': 'STATIC_REJECT'})
                continue
            domain = domains(p, other, distance)
            if distance == true_distance:
                assert all((domain[x] >> gauge[x]) & 1 for x in range(n)), 'Positive key pruned by projection'
            if result['matching_calls'] == limit:
                result.update(status='UNKNOWN_BUDGET', next_case=[other, distance])
                return result
            record = matching(domain)
            record['distance'] = distance
            result['matching_calls'] += 1
            result['edge_visits'] += record['edge_visits']
            anchor['cases'].append(record)
            if record['status'] == 'RELAXATION_MATCH':
                anchor['surviving_distances'].append(distance)
            elif distance == true_distance:
                raise AssertionError('Positive key pruned by Hall test')
        if not anchor['surviving_distances']:
            assert supplied_q is None, 'Positive excluded'
            result.update(status='EXCLUDED_TWO_ANCHOR_HALL', excluded_other=other)
            return result
    result['status'] = 'UNKNOWN_SURVIVES_HALL'
    return result
