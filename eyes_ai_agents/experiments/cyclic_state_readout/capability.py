"""Deterministic audit of the frozen N603 toy fits; no solver dependency."""
import hashlib
import json
import math
import random
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fixture():
    rng = random.Random(60371)
    wheel = rng.sample(range(83), 83)
    wheel = [(x-wheel[66]) % 83 for x in wheel]
    inverse = {v: i for i, v in enumerate(wheel)}
    offsets = [0, 1, 0, 8, 21, 37]
    operations = [(rng.randrange(6), rng.randrange(83)) for _ in range(16)]
    rows, phases = {}, {}
    for p in 'abcd':
        s = 0
        rows[p], phases[p] = [66, 66], [None, 0]
        local = [(rng.randrange(6), rng.randrange(83)) for _ in range(3)]
        for delta, center in local + operations:
            s = (s+delta) % 6
            phases[p].append(s)
            rows[p].append(inverse[(center+offsets[s]) % 83])
    return rows, phases, wheel, operations


def check(key, rows):
    wheel, phases = key['wheel'], key['phases']
    assert sorted(wheel) == list(range(83)) and wheel[66] == 0
    assert len(key['offsets']) == len(key['classes']) == 6
    assert key['offsets'][0] == 0 and key['offsets'][1] == 1
    assert key['offsets'][2] == key['offsets'][0]
    assert len(set(key['offsets'])) == 5
    # Reconstruct the free origin and alias gap allowed by the original fit.
    assert any(key['classes'] == [0 if (s-o) % 6 == 2 else (s-o) % 6
                                 for s in range(6)] for o in range(6))
    ops = []
    for p in rows:
        assert len(phases[p]) == len(rows[p]) == 21 and phases[p][1] == 0
        assert all(0 <= s < 6 for s in phases[p][1:])
    for j, i in enumerate(range(5, 21)):
        ds = {(phases[p][i]-phases[p][i-1]) % 6 for p in rows}
        assert len(ds) == 1
        c = key['centers'][j]
        assert 0 <= c < 83
        for p in rows:
            assert wheel[rows[p][i]] == (
                c+key['offsets'][key['classes'][phases[p][i]]]) % 83
        ops.append((next(iter(ds)), c))
    return ops


def emit(key, ops, state, j):
    delta, center = ops[j]
    state = (state+delta) % 6
    coord = (center+key['offsets'][key['classes'][state]]) % 83
    return state, key['wheel'].index(coord)


def replay(key, ops, word):
    state, out = 0, []
    for j in word:
        state, eye = emit(key, ops, state, j)
        out.append(eye)
    return out


def audit_fit(key, rows):
    ops = check(key, rows)
    used = {66} | {rows[p][i] for p in rows for i in range(5, 21)}
    free = sorted(set(range(83))-used)
    queue, paths = deque([0]), {0: []}
    candidate = None
    while queue:
        s = queue.popleft()
        for j in range(16):
            t, eye = emit(key, ops, s, j)
            word = paths[s]+[j]
            if eye in free and candidate is None:
                candidate = (word, eye)
            if t not in paths:
                paths[t] = word
                queue.append(t)
    assert candidate is not None and len(free) >= 2
    word, eye = candidate
    other = next(x for x in free if x != eye)
    changed = dict(key, wheel=key['wheel'][:])
    changed['wheel'][eye], changed['wheel'][other] = (
        changed['wheel'][other], changed['wheel'][eye])
    assert check(changed, rows) == ops
    before, after = replay(key, ops, word), replay(changed, ops, word)
    assert before != after
    # Directly count input-output ambiguities, without assuming input IDs are
    # distinct plaintext letters or claiming these eliminate the whole family.
    collisions = []
    for s in range(6):
        outputs = {}
        for j in range(16):
            t, x = emit(key, ops, s, j)
            for k, u in outputs.get(x, []):
                if ops[j] != ops[k]:
                    collisions.append(dict(phase=s, inputs=[k, j], eye=x,
                                           next_phases=[u, t]))
            outputs.setdefault(x, []).append((j, t))
    return dict(free_labels=free, free_permutations=str(math.factorial(len(free))),
                reachable_phases=sorted(paths), swapped_labels=[eye, other],
                word=word, original_outputs=before, changed_outputs=after,
                ambiguous_readouts=collisions), changed


def behavior_difference(a, b, ao, bo):
    queue, paths = deque([(0, 0)]), {(0, 0): []}
    while queue:
        s, t = queue.popleft()
        for j in range(16):
            u, x = emit(a, ao, s, j)
            v, y = emit(b, bo, t, j)
            word = paths[s, t]+[j]
            if x != y:
                return dict(word=word, generating_outputs=replay(a, ao, word),
                            blind_outputs=replay(b, bo, word))
            if (u, v) not in paths:
                paths[u, v] = word
                queue.append((u, v))
    return None


def main():
    receipt = json.loads((HERE/'alias_joint.json').read_bytes())
    corpus = json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert len(corpus) == 9 and sum(map(len, corpus.values())) == 1036
    rows, phases, wheel, true_ops = fixture()
    known, blind = (receipt['controls'][x] for x in ('known', 'blind'))
    assert known['wheel'] == wheel and known['phases'] == phases
    assert check(known, rows) == true_ops
    results, alternatives = {}, {}
    for name, key in [('known', known), ('blind', blind)]:
        results[name], alternatives[name] = audit_fit(key, rows)
    difference = behavior_difference(known, blind, true_ops, check(blind, rows))
    assert difference is not None
    files = [ROOT/'data/corpus.json', HERE/'alias_joint.json',
             HERE/'alias_joint.py', HERE/'CAPABILITY_PLAN.md', Path(__file__)]
    out = dict(hashes={str(p.relative_to(ROOT)): digest(p) for p in files},
               coordinates='zero-based header-inclusive half-open',
               full_corpus_symbols=1036, calibration_symbols=84,
               fitted_readouts=64, results=results,
               fixture_rows=rows, generating_operations=true_ops,
               generating_vs_blind=difference, alternative_keys=alternatives,
               target_statuses=[x['status'] for x in receipt['results']])
    (HERE/'capability.json').write_text(json.dumps(out, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k in
                      ('results', 'generating_vs_blind', 'target_statuses')}, indent=2))


if __name__ == '__main__':
    main()
