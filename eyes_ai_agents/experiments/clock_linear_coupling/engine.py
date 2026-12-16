"""N69 exact supplied-plaintext clock coupling; no language search or true-key input."""
import hashlib
import json


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def add(row, column, value, modulus):
    row[column] = (row.get(column, 0) + value) % modulus
    if not row[column]:
        del row[column]


def equations(raw, plain, n, alphabet):
    assert list(raw) == list(plain) and all(len(raw[k]) == len(plain[k]) for k in raw)
    assert all(c in range(n) for row in raw.values() for c in row)
    assert all(p in range(alphabet) for row in plain.values() for p in row)
    observed = sorted({p for row in plain.values() for p in row})
    anchor = observed[0]
    rows = [{'coeff': {0: 1}, 'rhs': 0, 'kind': 'q0'},
            {'coeff': {1: 1}, 'rhs': 1, 'kind': 'q1'},
            {'coeff': {n + anchor: 1}, 'rhs': 0, 'kind': 's_anchor'}]
    references = []
    for t in range(max(map(len, raw.values()))):
        present = [name for name in raw if t < len(raw[name])]
        reference = present[0]
        references.append([reference, t])
        for name in present[1:]:
            coeff = {}
            for column, value in ((raw[name][t], 1), (raw[reference][t], -1),
                                  (n + plain[name][t], -1), (n + plain[reference][t], 1)):
                add(coeff, column, value, n)
            rows.append({'coeff': coeff, 'rhs': 0, 'kind': 'column_difference',
                         'cell': [name, t], 'reference': [reference, t]})
    assert all(c in range(n + alphabet) for row in rows for c in row['coeff'])
    return rows, anchor, references


def solve(rows, variables, modulus):
    basis, reductions = {}, 0
    for i, original in enumerate(rows):
        row = {int(c): int(v) % modulus for c, v in original['coeff'].items() if int(v) % modulus}
        rhs, combination = original['rhs'] % modulus, {i: 1}
        while row:
            pivot = min(row)
            coefficient = row[pivot]
            if pivot not in basis:
                inverse = pow(coefficient, -1, modulus)
                row = {c: v * inverse % modulus for c, v in row.items()}
                combination = {c: v * inverse % modulus for c, v in combination.items()}
                basis[pivot] = (row, rhs * inverse % modulus, combination)
                break
            other, target, source = basis[pivot]
            for c, value in other.items():
                add(row, c, -coefficient * value, modulus)
            rhs = (rhs - coefficient * target) % modulus
            for c, value in source.items():
                add(combination, c, -coefficient * value, modulus)
            reductions += 1
        else:
            if rhs:
                inverse = pow(rhs, -1, modulus)
                certificate = [[c, v * inverse % modulus] for c, v in sorted(combination.items())]
                return {'status': 'LINEAR_UNSAT', 'variables': variables, 'modulus': modulus,
                        'input_rows': len(rows), 'processed_rows': i + 1, 'rank_before_contradiction': len(basis),
                        'reductions': reductions, 'contradiction': certificate}
    pivots = sorted(basis)
    free = sorted(set(range(variables)) - set(pivots))
    particular = [0] * variables
    for p in reversed(pivots):
        row, rhs, _ = basis[p]
        particular[p] = (rhs - sum(value * particular[c] for c, value in row.items() if c != p)) % modulus
    nullspace = []
    for f in free:
        vector = [0] * variables
        vector[f] = 1
        for p in reversed(pivots):
            row, _, _ = basis[p]
            vector[p] = -sum(value * vector[c] for c, value in row.items() if c != p) % modulus
        nullspace.append(vector)
    forced = [all(v[c] == 0 for v in nullspace) for c in range(variables)]
    return {'status': 'LINEAR_AFFINE_SPACE', 'variables': variables, 'modulus': modulus,
            'input_rows': len(rows), 'processed_rows': len(rows), 'rank': len(pivots), 'reductions': reductions,
            'pivots': pivots, 'free_variables': free, 'particular': particular, 'nullspace': nullspace, 'forced': forced}


def analyze(raw, plain, n=83, alphabet=26, cap=30):
    assert 1 <= alphabet <= cap <= n
    rows, anchor, references = equations(raw, plain, n, alphabet)
    linear = solve(rows, n + alphabet, n)
    result = {'n': n, 'alphabet': alphabet, 'cap': cap, 'anchor_letter': anchor,
              'ciphertext_sha256': digest(raw), 'hypothesis_sha256': digest(plain),
              'cells': sum(map(len, raw.values())), 'equations': len(rows), 'phase_references': references,
              'observed_raw': sorted({c for row in raw.values() for c in row}),
              'observed_letters': sorted({c for row in plain.values() for c in row}), 'linear': linear,
              'gauge_pairs': None, 'witness': None, 'phase_values': None}
    if linear['status'] == 'LINEAR_UNSAT':
        result['status'] = 'EXCLUDED_FIXED_TEXT_LINEAR_CONTRADICTION'
        return result
    fixed, x, null = linear['forced'], linear['particular'], linear['nullspace']
    phases = []
    for name, t in references:
        u, v = raw[name][t], n + plain[name][t]
        phases.append((x[v] - x[u]) % n if all((vec[v] - vec[u]) % n == 0 for vec in null) else None)
    result['phase_values'] = phases
    for start, size, label in ((0, n, 'Q'), (n, alphabet, 'S')):
        positions = {}
        for c in range(start, start + size):
            if fixed[c]:
                if x[c] in positions:
                    result['status'] = 'EXCLUDED_FIXED_TEXT_FORCED_' + label + '_COLLISION'
                    result['collision'] = [positions[x[c]] - start, c - start]
                    return result
                positions[x[c]] = c
    observed = result['observed_raw'] + [n + p for p in result['observed_letters']]
    if not all(fixed[c] for c in observed):
        result['status'] = 'UNKNOWN_LINEAR_AMBIGUITY'
        return result
    if any(vector != [int(c == f) for c in range(n + alphabet)] for f, vector in zip(linear['free_variables'], null)):
        result['status'] = 'UNKNOWN_NONUNIT_UNOBSERVED_DIRECTIONS'
        return result
    pairs = [[a, b] for a in range(1, n) for b in range(n)
             if all((a * x[n + p] + b) % n < cap for p in range(alphabet) if fixed[n + p])]
    result['gauge_pairs'] = pairs
    if not pairs:
        result['status'] = 'EXCLUDED_FIXED_TEXT_NO_CAP_GAUGE'
        return result
    q = x[:n]
    q_fillers = [c for c in range(n) if not fixed[c]]
    remaining = iter(sorted(set(range(n)) - {q[c] for c in range(n) if fixed[c]}))
    for c in q_fillers:
        q[c] = next(remaining)
    a, b = pairs[0]
    q = [(a * p) % n for p in q]
    s = [(a * x[n + p] + b) % n if fixed[n + p] else None for p in range(alphabet)]
    s_fillers = [p for p in range(alphabet) if not fixed[n + p]]
    remaining = iter(sorted(set(range(cap)) - {p for p in s if p is not None}))
    for p in s_fillers:
        s[p] = next(remaining)
    phases = [(s[plain[name][t]] - q[raw[name][t]]) % n for name, t in references]
    result['witness'] = {'scale': a, 'offset': b, 'q': q, 's': s, 'K': phases,
                         'unidentified_q_fillers': q_fillers, 'unidentified_s_fillers': s_fillers}
    result['status'] = 'COMPATIBLE_FIXED_CORE_WITH_MARKED_FILLERS'
    return result


def predictions(raw_full, prefix_result):
    output = []
    excluded = prefix_result['status'].startswith('EXCLUDED_')
    n = prefix_result['n']
    linear = prefix_result['linear']
    inverse = {} if excluded else {linear['particular'][n + p]: p for p in prefix_result['observed_letters'] if linear['forced'][n + p]}
    phases = prefix_result['phase_values']
    for name, row in raw_full.items():
        for t in range(2 * len(row) // 3, len(row)):
            prediction = None
            if excluded:
                reason = 'NO_PREFIX_MODEL'
            elif t >= len(phases):
                reason = 'UNKNOWN_UNTRAINED_PHASE'
            elif not linear['forced'][row[t]]:
                reason = 'UNKNOWN_UNIDENTIFIED_Q'
            elif phases[t] is None:
                reason = 'UNKNOWN_UNIDENTIFIED_PHASE'
            else:
                position = (linear['particular'][row[t]] + phases[t]) % n
                prediction = inverse.get(position)
                reason = 'KNOWN_FORCED_LETTER' if prediction is not None else 'UNKNOWN_UNTRAINED_SLOT'
            output.append({'panel': name, 'position': t, 'prediction': prediction, 'reason': reason})
    return output
