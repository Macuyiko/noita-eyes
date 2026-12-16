"""N48 stationary reserve token + long cycle: exact bundled necessary tests."""
import hashlib
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.token_union import engine as subset
from experiments.token_union.inputs import NAMES, LENGTHS, prefix, raw_controls, sha, digest


def seed(role, i, H=None):
    return int.from_bytes(hashlib.sha256(f'N48|2026102848|{role}|{i}|{H}'.encode()).digest()[:4], 'big') & 2147483647


def base(n):
    return [0, 1] + [2 + (p - 1) % (n - 2) for p in range(2, n)]


def encode(codes, initial):
    deck, raw = list(initial), []
    for h in codes:
        assert 0 < h < len(deck)
        deck[0], deck[h] = deck[h], deck[0]
        raw.append(deck[0])
        deck = deck[:2] + deck[-1:] + deck[2:-1]
    return raw


def groups(raw, H, n=83, cap=26, size=8):
    for name, row in raw.items():
        if row and row[0] == H:
            return {'top': H, 'status': 'REJECTED_TOP_ZERO', 'witness': {'panel': name, 'position': 0, 'card': H}}
    events = {c: [] for c in range(n) if c != H}
    for name, row in raw.items():
        owner, top = {c: c for c in events}, H
        for t, card in enumerate(row):
            assert card != top
            token = owner.pop(card)
            events[token].append({'panel': name, 'position': t, 'residue': t % (n - 2)})
            owner[top], top = token, card
    rows = [{'token': token, 'residues': sorted({e['residue'] for e in es}), 'count': len(es),
             'occurrences': es} for token, es in events.items()]
    rows.sort(key=lambda r: (-len(r['residues']), -r['count'], r['token']))
    counts, bundled = {r['token']: r['count'] for r in rows}, {}
    for f in sorted(events):
        selected = [r for r in rows if r['token'] != f][:min(size, n - 2)]
        cost = int(counts[f] > 0)
        cyclic_cap = cap - cost
        key = (tuple(r['token'] for r in selected), cyclic_cap)
        if key not in bundled:
            bundled[key] = {'selected': selected, 'cyclic_cap': cyclic_cap, 'members': []}
        bundled[key]['members'].append({'fixed_token': f, 'occurrences': counts[f], 'fixed_selector_cost': cost})
    grouped = sorted(bundled.values(), key=lambda g: g['members'][0]['fixed_token'])
    return {'top': H, 'status': 'GROUPS', 'all_patterns_sha256': digest(rows),
            'all_tokens_observed': all(counts.values()), 'groups': grouped}


def screen_top(raw, H, n=83, cap=26, size=8, limit=500000):
    result = groups(raw, H, n, cap, size)
    if result['status'] == 'REJECTED_TOP_ZERO':
        return result
    for g in result['groups']:
        g['search'] = subset.solve(g['selected'], n - 2, g['cyclic_cap'], limit)
        g['status'] = g['search']['status']
    result['status'] = 'EXCLUDED_TOP_ALL_FIXED_TOKENS' if all(g['status'] == 'UNSAT_SUBSET' for g in result['groups']) else 'UNKNOWN_TOP'
    result['tests'] = sum(g['search']['counts']['tests'] for g in result['groups'])
    return result


def screen(raw, n=83, cap=26, size=8, limit=500000):
    entries = [screen_top(raw, H, n, cap, size, limit) for H in range(n)]
    excluded = all(e['status'] in ('REJECTED_TOP_ZERO', 'EXCLUDED_TOP_ALL_FIXED_TOKENS') for e in entries)
    return {'status': 'EXCLUDED_STATIC_PLUS_CYCLE_MODEL' if excluded else 'UNKNOWN_FULL_MODEL',
            'n': n, 'cap': cap, 'subset_size': size, 'limit_per_group': limit, 'entries': entries,
            'tests': sum(e.get('tests', 0) for e in entries), 'visited_tops': len(entries),
            'groups_searched': sum(len(e.get('groups', [])) for e in entries)}


def sample(role, i, n=83, cap=26, sizes=None, stationary_active=False, rng=None):
    rng = rng if rng is not None else random.Random(seed(role, i))
    initial = rng.sample(range(n), n)
    active = [1] + rng.sample(range(2, n), cap - 1) if stationary_active else rng.sample(range(1, n), cap)
    sizes = sizes if sizes is not None else dict(zip(NAMES, LENGTHS))
    codes = {name: [rng.choice(active) for _ in range(length)] for name, length in sizes.items()}
    raw = {name: encode(row, initial) for name, row in codes.items()}
    return {'index': i, 'initial': initial, 'selectors': active, 'codes': codes, 'raw': raw, 'base': base(n)}


def tiny_inputs():
    rng, data = random.Random(seed('tiny', 0)), []
    for i in range(64):
        if i < 32:
            raw = sample('tiny', i, 5, 2, {str(j): 12 for j in range(3)}, rng=rng)['raw']
        else:
            raw = {}
            for j in range(3):
                row = [rng.randrange(5)]
                for _ in range(11):
                    row.append(rng.choice([c for c in range(5) if c != row[-1]]))
                raw[str(j)] = row
        data.append(raw)
    return data
