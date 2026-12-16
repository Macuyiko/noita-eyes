"""N53 independent direct q/s equations and exhaustive preflight checks.

No producer imports. Full-source scan auditing will be a separate entry point.
"""
import hashlib
import itertools
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def direct_rows(raw, text, p, alphabet):
    """Original q(current)-q(previous)-s(letter)=0, no path-count reduction."""
    matrix, at = [], 0
    for sequence in raw.values():
        previous = 0
        for t, current in enumerate(sequence[:len(sequence) * 2 // 3]):
            row = [0] * (p - 2 + alphabet + 1)
            for label, sign in ((current, 1), (previous, -1)):
                if label >= 2:
                    row[label - 2] += sign
                else:
                    row[-1] -= sign * label
            row[p - 2 + text[at + t]] -= 1
            matrix.append([c % p for c in row])
            previous = current
        at += len(sequence)
    return matrix


def rref(matrix, n, p):
    """Reverse-column Gauss-Jordan, not the producer's forward echelon basis."""
    rows = [[x % p for x in row] for row in matrix]
    used, pivots = 0, {}
    for column in reversed(range(n)):
        found = next((i for i in range(used, len(rows)) if rows[i][column]), None)
        if found is None:
            continue
        rows[used], rows[found] = rows[found], rows[used]
        inverse = pow(rows[used][column], -1, p)
        rows[used] = [(x * inverse) % p for x in rows[used]]
        for i in range(len(rows)):
            if i != used and rows[i][column]:
                scale = rows[i][column]
                rows[i] = [(a - scale * b) % p for a, b in zip(rows[i], rows[used])]
        pivots[column] = used
        used += 1
    consistent = not any(not any(row[:n]) and row[n] for row in rows)
    known = [None] * n
    if consistent:
        for column, i in pivots.items():
            if sum(c != 0 for c in rows[i][:n]) == 1:
                known[column] = rows[i][n]
    return consistent, known, rows


def oracle_keys(raw, p=5, alphabet=2):
    output = []
    for tail in itertools.permutations(range(2, p)):
        q = [0, 1] + list(tail)
        for increments in itertools.permutations(range(1, p), alphabet):
            inverse = {d: c for c, d in enumerate(increments)}
            required, valid, at = {}, True, 0
            for row in raw.values():
                previous = 0
                for t, current in enumerate(row[:len(row) * 2 // 3]):
                    difference = (q[current] - q[previous]) % p
                    if difference not in inverse:
                        valid = False
                        break
                    required[at + t] = inverse[difference]
                    previous = current
                at += len(row)
            if valid:
                output.append((q, list(increments), required))
    return output


def verify_preflight(report):
    assert report['schema'] == 'eyes-source-linear-preflight-v1'
    for path, expected in report['hashes'].items():
        assert sha(ROOT / path) == expected, path
    assert len(report['field_systems']) == 128
    systems_checked, assignments = 0, 0
    for item in report['field_systems']:
        matrix, n = item['matrix'], item['variables']
        solutions = []
        for values in itertools.product(range(5), repeat=n):
            assignments += 1
            if all(sum(a * b for a, b in zip(row[:-1], values)) % 5 == row[-1] % 5 for row in matrix):
                solutions.append(values)
        consistent, known, _ = rref(matrix, n, 5)
        assert item['consistent'] == bool(solutions) == consistent
        if solutions:
            for values in solutions:
                assert all(sum(a * b for a, b in zip(row[:-1], values)) % 5 == row[-1] % 5
                           for row, present in zip(item['basis'], item['active']) if present)
            for j, value in enumerate(known):
                if value is not None:
                    assert all(v[j] == value for v in solutions)
        systems_checked += 1
    assert len(report['tiny_models']) == 64
    candidates, rejections, unknowns, fixed = 0, 0, 0, 0
    for item in report['tiny_models']:
        raw = item['raw']
        assert list(map(len, raw.values())) == [4, 4]
        keys = oracle_keys(raw)
        assert len(item['statuses']) == 256
        for index, status in enumerate(item['statuses']):
            text = [(index >> bit) & 1 for bit in reversed(range(8))]
            matches = [(q, s) for q, s, required in keys if all(text[i] == c for i, c in required.items())]
            matrix = direct_rows(raw, text, 5, 2)
            consistent, known, _ = rref(matrix, 5, 5)
            if status == 0:
                assert not consistent and not matches
                rejections += 1
            elif status == 1:
                assert not matches
                rejections += 1
            elif status == 2:
                assert consistent and matches
                q = [0, 1] + known[:3]
                assert None not in q and sorted(q) == list(range(5))
                assert any(a == q and all(x is None or x == y for x, y in zip(known[3:], b)) for a, b in matches)
                fixed += 1
            else:
                assert status == 3 and consistent
                unknowns += 1
            candidates += 1
    assert report['budget_tests'] == {'zero_tested': 0, 'zero_complete': False,
                                      'one_tested': 1, 'one_complete': False,
                                      'two_tested': 2, 'two_complete': True}
    assert report['negative_key_fixtures_rejected'] == ['duplicate_q', 'zero_s', 'duplicate_s', 'wrong_gauge']
    assert report['source_suffix_leak_tests'] == 64
    assert report['target_fits'] == 0 and report['full_scans'] == 0
    assert report['preflight_gate_passed'] is True
    return {'systems_checked': systems_checked, 'literal_field_assignments': assignments,
            'tiny_models': 64, 'tiny_candidates': candidates, 'exact_rejections': rejections,
            'fixed_q_survivors': fixed, 'linear_unknowns': unknowns,
            'key_negatives': 4, 'budget_tests': 3, 'suffix_leak_tests': 64,
            'scope': 'Method preflight only; full83/source scans and target recovery not demonstrated.'}


if __name__ == '__main__':
    path = ROOT / 'results/source_linear_preflight.json'
    report = json.loads(path.read_text(encoding='utf-8'))
    result = verify_preflight(report)
    output = ROOT / 'results/source_linear_preflight_audit.json'
    audit = {'schema': 'eyes-source-linear-preflight-audit-v1', 'preflight_sha256': sha(path),
             'checker_sha256': sha(Path(__file__)), 'checks': result}
    content = json.dumps(audit, indent=2) + '\n'
    if output.exists():
        assert output.read_text(encoding='utf-8') == content
    else:
        output.write_text(content, encoding='utf-8')
    print('PASS N53 independent GF5/direct q-s exhaustive preflight; no full recovery claim')
    print(result)
    print('Audit SHA256:', sha(output))
