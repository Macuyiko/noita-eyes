"""N42 unknown-top wrapper around unchanged, hash-bound N41 branch fitting."""
import base64
import hashlib
import json
import sys
import time
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.reserve_assignment import engine as branch_engine


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':')).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def pack(value):
    raw = canonical(value)
    compressed = zlib.compress(raw, level=9)
    return {'encoding': 'canonical-json+zlib9+base64', 'json_bytes': len(raw),
            'compressed_bytes': len(compressed), 'json_sha256': hashlib.sha256(raw).hexdigest(),
            'compressed_sha256': hashlib.sha256(compressed).hexdigest(),
            'data': base64.b64encode(compressed).decode('ascii')}


def admission(raw, H, n, cap):
    for name, row in raw.items():
        if row and row[0] == H:
            return {'top': H, 'status': 'REJECTED_TOP_ZERO',
                    'witness': {'panel': name, 'position': 0, 'card': H}}
    labels, rows, counts, anchor, locked = branch_engine.table(raw, H, n)
    if len(locked) > cap:
        support = [{'panel': name, 'position': t, 'residue': residue}
                   for name, events in rows.items() for t, (b, residue) in enumerate(events) if b == anchor]
        return {'top': H, 'status': 'REJECTED_TOP_ANCHOR_BOUND', 'anchor': labels[anchor],
                'locked': locked, 'supporting_occurrences': support}
    return {'top': H, 'status': 'ADMITTED', 'anchor': labels[anchor], 'locked': locked,
            'unobserved_tokens': [labels[b] for b in range(n - 1) if not counts[b].sum()]}


def fit(raw, seed, n=83, cap=26, restarts=8, iterations=50, safety_seconds=600):
    records, selected = [], None
    begun = time.monotonic()
    assignments = restart_count = 0
    for H in range(n):
        if safety_seconds is not None and time.monotonic() - begun >= safety_seconds:
            break
        entry = admission(raw, H, n, cap)
        if entry['status'] == 'ADMITTED':
            fitted = branch_engine.fit(raw, H, seed + 100000 * H, n, cap, restarts, iterations, None)
            assert fitted['status'] == 'FINISHED'
            entry['status'] = 'FITTED'
            entry['trace'] = pack(fitted)
            entry['best'] = fitted['best']
            assignments += fitted['assignments']
            restart_count += len(fitted['restarts'])
            if selected is None or fitted['best']['error'] < selected['error']:
                selected = {'top': H, 'anchor': fitted['anchor'], 'labels': fitted['labels'], **fitted['best']}
        records.append(entry)
    status = 'UNKNOWN_SAFETY_LIMIT' if len(records) < n else 'FINISHED' if selected else 'NO_CANDIDATE_UNKNOWN'
    return {'status': status, 'seed': seed, 'n': n, 'cap': cap,
            'requested_restarts_per_top': restarts, 'requested_iterations_per_restart': iterations,
            'branches': records, 'selected': selected, 'visited_tops': len(records),
            'restarts': restart_count, 'global_assignments': assignments,
            'zero_error_tops': [b['top'] for b in records if b['status'] == 'FITTED' and b['best']['error'] == 0],
            'branch_best_errors': [[b['top'], b['best']['error']] for b in records if b['status'] == 'FITTED'],
            'wall_seconds': time.monotonic() - begun}
