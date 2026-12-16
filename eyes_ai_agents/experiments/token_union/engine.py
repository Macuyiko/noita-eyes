"""N45 exact necessary-subset DFS with enforced position-test accounting."""
import hashlib
import json


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def patterns(raw, H, n=83, size=8):
    for name, row in raw.items():
        if row and row[0] == H:
            return {'top': H, 'status': 'REJECTED_TOP_ZERO', 'witness': {'panel': name, 'position': 0, 'card': H}}
    all_rows = {c: [] for c in range(n) if c != H}
    for name, row in raw.items():
        owner, top = {c: c for c in all_rows}, H
        for t, card in enumerate(row):
            assert card != top, 'nonzero selector model cannot fit adjacent repeat'
            token = owner.pop(card)
            all_rows[token].append({'panel': name, 'position': t, 'residue': t % (n - 1)})
            owner[top] = token
            top = card
    rows = [{'token': token, 'residues': sorted({e['residue'] for e in events}),
             'count': len(events), 'occurrences': events} for token, events in all_rows.items()]
    rows.sort(key=lambda row: (-len(row['residues']), -row['count'], row['token']))
    return {'top': H, 'status': 'PATTERNS', 'selected': rows[:min(size, n - 1)], 'all_patterns_sha256': digest(rows)}


class Budget(Exception):
    pass


def solve(rows, m=82, cap=26, limit=500000):
    assert rows and len(rows) <= m and limit >= 0
    for row in rows:
        assert row['residues'] == sorted(set(row['residues']))
        assert all(0 <= d < m for d in row['residues'])
    input_hash = digest(rows)
    header = {'m': m, 'cap': cap, 'limit': limit, 'patterns_sha256': input_hash}
    transcript = hashlib.sha256(json.dumps(header, sort_keys=True, separators=(',', ':')).encode())
    width = (m + 7) // 8
    mask = (1 << m) - 1
    bits = [sum(1 << d for d in row['residues']) for row in rows]
    shifted = [[((b << p) | (b >> (m - p))) & mask if p else b for p in range(m)] for b in bits]
    failed = set()
    counts = {'tests': 0, 'calls': 0, 'expanded_states': 0, 'cache_hits': 0, 'used_prunes': 0, 'union_prunes': 0}

    def tick():
        if counts['tests'] >= limit:
            transcript.update(b'B')
            raise Budget
        counts['tests'] += 1

    def visit(depth, used, union, positions):
        counts['calls'] += 1
        transcript.update(b'E' + bytes([depth]) + used.to_bytes(width, 'little') + union.to_bytes(width, 'little'))
        if depth == len(rows):
            transcript.update(b'W')
            return positions
        state = (depth, used, union)
        if state in failed:
            counts['cache_hits'] += 1
            transcript.update(b'M')
            return None
        counts['expanded_states'] += 1
        transcript.update(b'X')
        for p in range(m):
            tick()
            transcript.update(b'T' + bytes([p]))
            if used & (1 << p):
                counts['used_prunes'] += 1
                transcript.update(b'U')
                continue
            next_union = union | shifted[depth][p]
            if next_union.bit_count() > cap:
                counts['union_prunes'] += 1
                transcript.update(b'P')
                continue
            transcript.update(b'C')
            answer = visit(depth + 1, used | 1 << p, next_union, positions + [p])
            if answer is not None:
                return answer
        failed.add(state)
        transcript.update(b'F')
        return None

    positions = None
    try:
        tick()
        transcript.update(b'R' + bits[0].to_bytes(width, 'little'))
        if bits[0].bit_count() > cap:
            counts['union_prunes'] += 1
            transcript.update(b'P')
        else:
            positions = visit(1, 1, bits[0], [0])
        status = 'SAT_SUBSET' if positions is not None else 'UNSAT_SUBSET'
    except Budget:
        status = 'UNKNOWN_BUDGET'
    union = sorted({(d + p) % m for row, p in zip(rows, positions) for d in row['residues']}) if positions is not None else None
    assert counts['tests'] <= limit
    return {'status': status, **header, 'counts': counts, 'positions': positions, 'union': union,
            'failed_states': len(failed), 'failed_states_sha256': digest(sorted([list(s) for s in failed])),
            'search_sha256': transcript.hexdigest()}


def screen(raw, n=83, cap=26, size=8, limit=500000):
    entries = []
    for H in range(n):
        entry = patterns(raw, H, n, size)
        if entry['status'] == 'PATTERNS':
            entry['search'] = solve(entry['selected'], n - 1, cap, limit)
            entry['status'] = entry['search']['status']
        entries.append(entry)
    refuted = all(e['status'] in ('REJECTED_TOP_ZERO', 'UNSAT_SUBSET') for e in entries)
    return {'status': 'EXCLUDED_FROZEN_PREFIX_MODEL' if refuted else 'UNKNOWN_FULL_MODEL',
            'n': n, 'cap': cap, 'subset_size': size, 'limit_per_top': limit,
            'entries': entries, 'tests': sum(e.get('search', {}).get('counts', {}).get('tests', 0) for e in entries),
            'visited_tops': len(entries)}
