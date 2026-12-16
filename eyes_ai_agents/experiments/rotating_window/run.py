"""Exact rotating-window domains and matching; no external executable code."""
import hashlib
import itertools
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from eyes import NAMES, load_corpus

SEED = 2026102726


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def domains(raw, n, cap, step):
    allowed = [set(range(n)) for _ in range(n)]
    phases = [{(p - step * i) % n for p in range(cap)} for i in range(n)]
    for row in raw.values():
        for i, value in enumerate(row):
            allowed[value].intersection_update(phases[i % n])
    return [sorted(row) for row in allowed]


def solve(raw, n, cap, step):
    allowed = domains(raw, n, cap, step)
    common = {'step': step, 'domains_sha256': digest(allowed)}
    empty = next((c for c, row in enumerate(allowed) if not row), None)
    if empty is not None:
        return dict(common, status='EXCLUDED', certificate={'kind': 'EMPTY_DOMAIN', 'labels': [empty], 'neighbors': []})
    right = [-1] * n

    def augment(c, seen):
        for p in allowed[c]:
            if p in seen:
                continue
            seen.add(p)
            if right[p] == -1 or augment(right[p], seen):
                right[p] = c
                return True
        return False

    for c in range(n):
        augment(c, set())
    left = [-1] * n
    for p, c in enumerate(right):
        if c >= 0:
            left[c] = p
    if -1 not in left:
        return dict(common, status='COMPATIBLE', q=left, key_sha256=digest(left))
    reached = {c for c in range(n) if left[c] == -1}
    queue = list(sorted(reached))
    for c in queue:
        for p in allowed[c]:
            if right[p] >= 0 and right[p] not in reached:
                reached.add(right[p])
                queue.append(right[p])
    neighbors = sorted({p for c in reached for p in allowed[c]})
    assert len(neighbors) < len(reached)
    return dict(common, status='EXCLUDED', certificate={'kind': 'HALL', 'labels': sorted(reached), 'neighbors': neighbors})


def predict(raw, q, step, n):
    return {name: [(q[c] + step * i) % n for i, c in enumerate(row)] for name, row in raw.items()}


def encrypt(plain, q, step, n):
    inverse = [q.index(i) for i in range(n)]
    return {name: [inverse[(p - step * i) % n] for i, p in enumerate(row)] for name, row in plain.items()}


def tiny_cases():
    rng, records = random.Random(SEED), []
    for i in range(64):
        cap, step = i % 4 + 1, i // 4 % 5
        if i < 32:
            raw = {name: [rng.randrange(5) for _ in range(8)] for name in ('A', 'B')}
        else:
            q = rng.sample(range(5), 5)
            plain = {name: [rng.randrange(cap) for _ in range(8)] for name in ('A', 'B')}
            raw = encrypt(plain, q, step, 5)
        witnesses = []
        for q in itertools.permutations(range(5)):
            if all(x < cap for row in predict(raw, q, step, 5).values() for x in row):
                witnesses.append(q)
        fitted = solve(raw, 5, cap, step)
        assert bool(witnesses) == (fitted['status'] == 'COMPATIBLE')
        records.append({'n': 5, 'cap': cap, 'raw': raw, 'oracle_count': len(witnesses), 'fit': fitted})
    return records


def rich_plant(index):
    n, cap = (7, 3) if index < 16 else (11, 4)
    rng = random.Random(SEED + 100 + index)
    q, step = rng.sample(range(n), n), rng.randrange(1, n)
    plain = {str(p): [p] * (2 * n) + [rng.randrange(cap) for _ in range(n)] for p in range(cap)}
    return n, cap, step, q, plain, encrypt(plain, q, step, n)


def full_plant(index, lengths):
    cap, step = (26, 40) if index < 8 else (41, 41)
    rng = random.Random(SEED + 200 + index)
    q = rng.sample(range(83), 83)
    plain = {name: [rng.randrange(cap) for _ in range(lengths[name])] for name in NAMES}
    return cap, step, q, plain, encrypt(plain, q, step, 83)


def prefix(raw):
    return {name: row[:len(row) * 2 // 3] for name, row in raw.items()}


def suffix_coverage(raw, q, step, n, cap):
    decoded = predict(raw, q, step, n)
    suffix = [x for name, row in decoded.items() for x in row[len(row) * 2 // 3:]]
    return {'supported': sum(x < cap for x in suffix), 'total': len(suffix)}


def gates(lengths):
    result = {'tiny': tiny_cases(), 'rich': [], 'full': []}
    for i in range(32):
        n, cap, step, q, plain, raw = rich_plant(i)
        allowed = domains(prefix(raw), n, cap, step)
        fitted = solve(prefix(raw), n, cap, step)
        assert allowed == [[x] for x in q] and fitted['q'] == q
        assert predict(raw, fitted['q'], step, n) == plain
        result['rich'].append({'n': n, 'cap': cap, 'step': step, 'q': q,
                               'raw_sha256': digest(raw), 'plain_sha256': digest(plain), 'fit': fitted,
                               'suffix': suffix_coverage(raw, fitted['q'], step, n, cap)})
    for i in range(16):
        cap, step, q, plain, raw = full_plant(i, lengths)
        assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
        allowed = domains(prefix(raw), 83, cap, step)
        assert all(q[c] in allowed[c] for c in range(83))
        fitted = solve(prefix(raw), 83, cap, step)
        assert fitted['status'] == 'COMPATIBLE'
        assert predict(raw, q, step, 83) == plain
        result['full'].append({'cap': cap, 'step': step, 'q': q, 'planted_key_sha256': digest(q),
                               'raw_sha256': digest(raw), 'plain_sha256': digest(plain), 'fit': fitted,
                               'suffix': suffix_coverage(raw, fitted['q'], step, 83, cap),
                               'exact_planted_q': fitted['q'] == q})
    return result


def main():
    output = ROOT / 'results/rotating_window.json'
    assert not output.exists(), 'Preserve original report'
    corpus = load_corpus()
    lengths = {name: len(corpus[name]) for name in NAMES}
    assert sum(lengths.values()) == 1036
    receipt = json.loads((HERE / 'resources/receipt.json').read_text())
    for name, record in receipt['files'].items():
        assert file_hash(HERE / 'resources' / name) == record['sha256']
    report = {'schema': 'eyes-rotating-window-exact-v1', 'seed': SEED, 'n': 83, 'cap': 41,
              'coordinates': 'zero-based,header-inclusive,half-open', 'lengths': lengths,
              'analysis_symbols_loaded': 1036, 'training_symbols': 688, 'suffix_symbols': 348,
              'scope': 'Arbitrary shared83wheel;allsteps0..82;contiguousactivewindowL<=41;allfirstsymbols;commonphase.',
              'gates': gates(lengths), 'target': [], 'controls': [],
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): file_hash(p) for p in
                         (ROOT / 'data/corpus.json', Path(__file__), HERE / 'check.py', HERE / 'prepare.py',
                          HERE / 'test_engine.py', HERE / 'PROTOCOL.md', HERE / 'resources/receipt.json')}, 'run_status': 'running'}

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    for dataset in range(17):
        permutation = list(range(83)) if dataset == 0 else random.Random(SEED + 400 + dataset - 1).sample(range(83), 83)
        raw = {name: [permutation[x] for x in corpus[name]] for name in NAMES}
        records = []
        for step in range(83):
            fitted = solve(prefix(raw), 83, 41, step)
            if fitted['status'] == 'COMPATIBLE':
                fitted['suffix'] = suffix_coverage(raw, fitted['q'], step, 83, 41)
            records.append(fitted)
        if dataset == 0:
            report['target'] = records
        else:
            assert [x['status'] for x in records] == [x['status'] for x in report['target']]
            report['controls'].append({'index': dataset - 1, 'permutation_sha256': digest(permutation),
                                       'raw_sha256': digest(raw), 'fits': records})
        save()
    report['run_status'] = 'finished;independent audit pending'
    save()
    print('Target exclusions:', sum(x['status'] == 'EXCLUDED' for x in report['target']), '/83')
    print('Report SHA256:', file_hash(output))


if __name__ == '__main__':
    main()
