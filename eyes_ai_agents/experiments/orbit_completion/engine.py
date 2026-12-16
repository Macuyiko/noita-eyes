"""N47 exact eight-row search plus all-token parity-capacity necessity."""
import hashlib
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.reserve_stride_classes import engine as source

digest, sha, prefix = source.digest, source.sha, source.prefix


def seed(role, i, H=None):
    return int.from_bytes(hashlib.sha256(f'N47|2026102847|{role}|{i}|{H}'.encode()).digest()[:4], 'big') & 2147483647


def patterns(raw, H, n=83, size=8):
    value = source.patterns(raw, H, n, n - 1, 2)
    if value['status'] == 'REJECTED_TOP_ZERO':
        return value
    rows = value['selected']
    return {**value, 'selected': rows[:min(size, n - 1)],
            'richness': [{'token': r['token'], 'richness': len(r['residues'])} for r in rows]}


def capacity(richness, depth, used, union, m=82, cap=26):
    half = m // 2
    even = sum(1 << p for p in range(0, m, 2))
    e, o = (used & even).bit_count(), (used & ~even).bit_count()
    E, O = (union & even).bit_count(), (union & ~even).bit_count()
    if e > half or o > half:
        return False, None, 0
    remaining = richness[depth:]
    maximum = max(remaining, default=0)
    greater = [sum(r > c for r in remaining) for c in range(cap + 1)]
    checks = 0
    for a in range(cap + 1):
        for b in range(cap - a + 1):
            checks += 1
            if a > half or b > half or E > a or O > b or maximum > max(a, b):
                continue
            if greater[b] <= half - e and greater[a] <= half - o:
                return True, [a, b], checks
    return False, None, checks


class Budget(Exception):
    pass


def solve(rows, richness, m=82, cap=26, limit=500000):
    assert m % 2 == 0 and len(richness) == m and limit >= 0 and rows
    assert [r['token'] for r in rows] == [r['token'] for r in richness[:len(rows)]]
    assert all(len(r['residues']) == richness[i]['richness'] for i, r in enumerate(rows))
    values = [r['richness'] for r in richness]
    header = {'m': m, 'cap': cap, 'limit': limit, 'patterns_sha256': digest(rows), 'richness_sha256': digest(richness)}
    trace = hashlib.sha256(json.dumps(header, sort_keys=True, separators=(',', ':')).encode())
    width, mask = (m + 7) // 8, (1 << m) - 1
    bits = [sum(1 << d for d in row['residues']) for row in rows]
    shifts = [[((v << p) | (v >> (m - p))) & mask if p else v for p in range(m)] for v in bits]
    counts = {k: 0 for k in ('tests', 'calls', 'expanded_states', 'cache_hits', 'used_prunes', 'union_prunes',
                             'capacity_calls', 'capacity_pairs', 'capacity_prunes')}
    failed = set()

    def tick():
        if counts['tests'] >= limit:
            trace.update(b'B')
            raise Budget
        counts['tests'] += 1

    def permitted(depth, used, union):
        counts['capacity_calls'] += 1
        yes, pair, checks = capacity(values, depth, used, union, m, cap)
        counts['capacity_pairs'] += checks
        trace.update(b'A' + checks.to_bytes(4, 'little'))
        if yes:
            trace.update(b'Y' + bytes(pair))
        else:
            counts['capacity_prunes'] += 1
            trace.update(b'N')
        return yes

    def dfs(depth, used, union, path):
        counts['calls'] += 1
        trace.update(b'E' + bytes([depth]) + used.to_bytes(width, 'little') + union.to_bytes(width, 'little'))
        if depth == len(rows):
            trace.update(b'W')
            return path
        key = (depth, used, union)
        if key in failed:
            counts['cache_hits'] += 1
            trace.update(b'M')
            return None
        counts['expanded_states'] += 1
        trace.update(b'X')
        for p in range(m):
            tick()
            trace.update(b'T' + bytes([p]))
            if used & 1 << p:
                counts['used_prunes'] += 1
                trace.update(b'U')
                continue
            covered = union | shifts[depth][p]
            if covered.bit_count() > cap:
                counts['union_prunes'] += 1
                trace.update(b'P')
                continue
            new_used = used | 1 << p
            if not permitted(depth + 1, new_used, covered):
                continue
            trace.update(b'C')
            answer = dfs(depth + 1, new_used, covered, path + [p])
            if answer is not None:
                return answer
        failed.add(key)
        trace.update(b'F')
        return None

    path = None
    try:
        tick()
        trace.update(b'R' + bits[0].to_bytes(width, 'little'))
        if bits[0].bit_count() > cap:
            counts['union_prunes'] += 1
            trace.update(b'P')
        elif permitted(1, 1, bits[0]):
            path = dfs(1, 1, bits[0], [0])
        status = 'SAT_SUBSET_CAPACITY' if path is not None else 'UNSAT_SUBSET_CAPACITY'
    except Budget:
        status = 'UNKNOWN_BUDGET'
    union = sorted({(d + p) % m for row, p in zip(rows, path) for d in row['residues']}) if path is not None else None
    pair = capacity(values, len(rows), sum(1 << p for p in path), sum(1 << p for p in union), m, cap)[1] if path is not None else None
    assert counts['tests'] <= limit
    occupancy = [sum(p % 2 == parity for p in path) for parity in (0, 1)] if path is not None else None
    return {**header, 'status': status, 'counts': counts, 'positions': path, 'union': union, 'capacity_pair': pair, 'used_parity_counts': occupancy,
            'failed_states': len(failed), 'failed_states_sha256': digest(sorted([list(s) for s in failed])),
            'search_sha256': trace.hexdigest()}


def screen(raw, n=83, cap=26, size=8, limit=500000):
    entries = []
    for H in range(n):
        entry = patterns(raw, H, n, size)
        if entry['status'] == 'PATTERNS':
            entry['search'] = solve(entry['selected'], entry['richness'], n - 1, cap, limit)
            entry['status'] = entry['search']['status']
        entries.append(entry)
    excluded = all(e['status'] in ('REJECTED_TOP_ZERO', 'UNSAT_SUBSET_CAPACITY') for e in entries)
    return {'status': 'EXCLUDED_CLASS2_PREFIX_MODEL' if excluded else 'UNKNOWN_FULL_MODEL', 'n': n, 'cap': cap,
            'stride': 2, 'subset_size': size, 'limit_per_top': limit, 'entries': entries,
            'tests': sum(e.get('search', {}).get('counts', {}).get('tests', 0) for e in entries)}


def sample(role, i, n=83, cap=26, sizes=None, rng=None):
    rng = rng if rng is not None else random.Random(seed(role, i))
    return source.sample(role, i, n, 2, cap, sizes, rng)


def tiny_inputs():
    rng, data = random.Random(seed('tiny', 0)), []
    for i in range(64):
        if i < 32:
            raw = sample('tiny', i, 5, 2, {str(j): 12 for j in range(3)}, rng)['raw']
        else:
            raw = {}
            for j in range(3):
                row = [rng.randrange(5)]
                for _ in range(11):
                    row.append(rng.choice([c for c in range(5) if c != row[-1]]))
                raw[str(j)] = row
        data.append(raw)
    return data
