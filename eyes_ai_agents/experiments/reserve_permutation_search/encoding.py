"""N50 joint unknown-top CNF; reuses the immutable N49 base encoding."""
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.reserve_permutation import engine as base

digest, sha, prefix = base.digest, base.sha, base.prefix


def build(raw, n, cap):
    s = base.layout(n, max(map(len, raw.values())) - 1, cap)
    streams = [base.tokens(raw, h, n) for h in range(n)]
    z = [s['variables'] + 1 + h for h in range(n)]
    conditional = sum(1 if r['status'] == 'REJECTED_TOP_ZERO' else len(r['observations']) for r in streams)
    count = s['fixed_clauses'] + s['counter_clauses'] + 1 + n * (n - 1) // 2 + 2 * n + conditional
    return {'base': s, 'n': n, 'cap': cap, 'tops': z, 'streams': streams, 'variables': s['variables'] + n,
            'clauses': count, 'raw_sha256': digest(raw)}


def clauses(ctx):
    s, n, z = ctx['base'], ctx['n'], ctx['tops']
    yield from base.clauses(s, [])
    yield list(z)
    for h in range(n):
        for j in range(h + 1, n):
            yield [-z[h], -z[j]]
    for h in range(n):
        yield [-z[h], base.P(s, h, h)]
        yield [-z[h], -base.C(s, 0, h)]
    for h, info in enumerate(ctx['streams']):
        if info['status'] == 'REJECTED_TOP_ZERO':
            yield [-z[h]]
        else:
            for t, b in info['observations']:
                yield [-z[h], base.C(s, t, info['labels'][b])]


def stream(ctx, value=None, consumer=None):
    header = f'p cnf {ctx["variables"]} {ctx["clauses"]}\n'.encode()
    h, size, count, literals, bad = hashlib.sha256(header), len(header), 0, 0, 0
    for clause in clauses(ctx):
        line = (' '.join(map(str, clause)) + ' 0\n').encode()
        h.update(line)
        size += len(line)
        count += 1
        literals += len(clause)
        if value is not None:
            bad += not any(value[abs(v)] == (v > 0) for v in clause)
        if consumer is not None:
            consumer(clause)
    assert count == ctx['clauses']
    return {'variables': ctx['variables'], 'clauses': count, 'literals': literals, 'bytes': size,
            'sha256': h.hexdigest(), 'violated_clauses': bad if value is not None else None}


def embed(key, n):
    H, labels = key['top'], key['labels']
    F = list(range(n))
    for i, card in enumerate(labels):
        F[card] = labels[key['F'][i]]
    A = sorted(labels[b] for b in key['A'])
    return H, F, A


def assignment(ctx, key):
    H, F, A = embed(key, ctx['n'])
    value = base.assignment(ctx['base'], F, A) + [False] * ctx['n']
    value[ctx['tops'][H]] = True
    return value


def extract(ctx, model):
    assert len(model) == ctx['variables'] and {abs(v) for v in model} == set(range(1, ctx['variables'] + 1))
    value = [False] * (ctx['variables'] + 1)
    for v in model:
        value[abs(v)] = v > 0
    s, n = ctx['base'], ctx['n']
    tops = [h for h in range(n) if value[ctx['tops'][h]]]
    assert len(tops) == 1
    H = tops[0]
    F = [next(j for j in range(n) if value[base.P(s, b, j)]) for b in range(n)]
    A = [b for b in range(n) if value[base.C(s, 0, b)]]
    assert sorted(F) == list(range(n)) and F[H] == H and H not in A and len(A) <= ctx['cap']
    labels = [b for b in range(n) if b != H]
    key = {'top': H, 'labels': labels, 'F': [labels.index(F[b]) for b in labels], 'A': [labels.index(b) for b in A]}
    return key, value
