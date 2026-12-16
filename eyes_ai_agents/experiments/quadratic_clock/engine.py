"""N63 complete coefficient/unary-domain matching model, not a relaxation."""
import hashlib
import json
from experiments.clock_hall.engine import bits, matching, rotate


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N63|2026102963|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def coefficients(n):
    return [(0, b) for b in range(n // 2 + 1)] + [(a, b) for a in range(1, n // 2 + 1) for b in range(n)]


def supports(domain, assignment):
    """Alternating-cycle SCC criterion for ALL supported perfect-matching edges."""
    n = len(domain)
    owner = [0] * n
    for x, p in enumerate(assignment):
        owner[p] = x
    graph = [[owner[p] for p in bits(mask)] for mask in domain]
    index, low, component = [-1] * n, [0] * n, [-1] * n
    stack, active = [], set()
    clock, count = 0, 0
    def visit(x):
        nonlocal clock, count
        index[x] = low[x] = clock
        clock += 1
        stack.append(x)
        active.add(x)
        for y in graph[x]:
            if index[y] == -1:
                visit(y)
                low[x] = min(low[x], low[y])
            elif y in active:
                low[x] = min(low[x], index[y])
        if low[x] == index[x]:
            while True:
                y = stack.pop()
                active.remove(y)
                component[y] = count
                if y == x:
                    break
            count += 1
    for x in range(n):
        if index[x] == -1:
            visit(x)
    return [sum(1 << p for p in bits(domain[x]) if component[x] == component[owner[p]]) for x in range(n)]


def decide(raw, n, cap, a, b):
    full = (1 << n) - 1
    domain = [full] * n
    shrinking = [[] for _ in range(n)]
    masks = [rotate((1 << cap) - 1, -(a * t * t + b * t), n) for t in range(n)]
    for name, row in raw.items():
        for t, c in enumerate(row):
            new = domain[c] & masks[t % n]
            if new != domain[c]:
                shrinking[c].append([name, t])
                domain[c] = new
            if new == 0:
                return {'a': a, 'b': b, 'status': 'EMPTY_DOMAIN', 'raw_label': c,
                        'occurrences': shrinking[c], 'matching_calls': 0}
    result = matching(domain)
    result['a'], result['b'], result['matching_calls'] = a, b, 1
    if result['status'] == 'RELAXATION_MATCH':
        result['status'] = 'COMPATIBLE_MECHANICAL_KEY'
        result['supported_positions'] = supports(domain, result['assignment'])
        result['forced_raw_labels'] = sum(mask.bit_count() == 1 for mask in result['supported_positions'])
    return result


def scan(raw, n, cap):
    return [decide(raw, n, cap, a, b) for a, b in coefficients(n)]


def diagnose(raw, prefix_results, n, cap):
    pool = [r for r in prefix_results if r['status'] == 'COMPATIBLE_MECHANICAL_KEY']
    if not pool:
        return {'status': 'NO_TRAINING_KEY', 'coefficient_count': 0, 'rank_masks': None,
                'suffix_all_legal': 0, 'suffix_some_legal': 0, 'suffix_none_legal': 0, 'suffix_point_identified': 0}
    masks = {}
    counts = {'all': 0, 'some': 0, 'none': 0, 'point': 0}
    active = (1 << cap) - 1
    for name, row in raw.items():
        output = []
        cut = 2 * len(row) // 3
        for t, c in enumerate(row):
            mask = 0
            for key in pool:
                phase = key['a'] * t * t + key['b'] * t
                mask |= rotate(key['supported_positions'][c], phase, n)
            assert mask
            output.append(mask)
            if t < cut:
                assert mask & ~active == 0
            else:
                counts['all' if mask & ~active == 0 else ('some' if mask & active else 'none')] += 1
                counts['point'] += mask.bit_count() == 1
        masks[name] = output
    return {'status': 'FROZEN_PREFIX_VERSION_SPACE_RANK_SETS', 'coefficient_count': len(pool), 'rank_masks': masks,
            'suffix_all_legal': counts['all'], 'suffix_some_legal': counts['some'],
            'suffix_none_legal': counts['none'], 'suffix_point_identified': counts['point']}


def dataset(raw, n, cap):
    prefix = {name: row[:2 * len(row) // 3] for name, row in raw.items()}
    training = scan(prefix, n, cap)
    diagnostic = diagnose(raw, training, n, cap)
    extension = [decide(raw, n, cap, r['a'], r['b']) for r in training if r['status'] == 'COMPATIBLE_MECHANICAL_KEY']
    pcount = sum(r['status'] == 'COMPATIBLE_MECHANICAL_KEY' for r in training)
    fcount = sum(r['status'] == 'COMPATIBLE_MECHANICAL_KEY' for r in extension)
    return {'n': n, 'cap': cap, 'prefix_cells': sum(map(len, prefix.values())), 'full_cells': sum(map(len, raw.values())),
            'prefix': training, 'prefix_rank_diagnostic': diagnostic, 'extension': extension,
            'prefix_compatible_coefficients': pcount, 'full_compatible_coefficients': fcount,
            'prefix_matching_calls': sum(r['matching_calls'] for r in training),
            'extension_matching_calls': sum(r['matching_calls'] for r in extension),
            'status': ('EXCLUDED_BY_PREFIX' if not pcount else ('EXCLUDED_BY_FULL_EXTENSION' if not fcount else 'MECHANICALLY_COMPATIBLE_NOT_MEANING'))}
