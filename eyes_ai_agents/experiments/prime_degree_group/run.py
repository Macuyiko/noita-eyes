"""N35 finite conditional-theorem audit, no ciphertext-key or plaintext fit."""
import hashlib
import json
import math
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.prime_degree_group import algebra as a
from experiments.prime_degree_group import check

SEED = 2026102835
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
WINDOWS = [('E2', 39, 'E2', 74, 32), ('E4', 57, 'E5', 58, 33), ('E4', 68, 'W4', 71, 34)]
COMMIT = 'd156c77517883c8fc4f58d5e8f601a4bc9de8844'


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_audit():
    folder = HERE / 'resources'
    receipt = json.loads((folder / 'receipt.json').read_text())
    assert receipt['status'] == 'CACHED' and receipt['commit'] == COMMIT
    files = {}
    for path, record in receipt['files'].items():
        raw = (folder / record['cache']).read_bytes()
        assert len(raw) == record['bytes'] and hashlib.sha256(raw).hexdigest() == record['sha256']
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == record['git_blob_sha1']
        files[path] = raw.decode('utf-8')
    block = files['data/gps1.g'].split('PRIMGRP[83]:=[', 1)[1].split('];', 1)[0]
    entries = [json.loads(line.strip().rstrip(',')) for line in block.splitlines() if line.strip()]
    assert entries == [['Prime', 1], ['Prime', 2], ['Prime', 41], ['Prime', 82], ['Alt'], ['Sym']]
    cohorts = files['lib/cohorts.grp'].split('COHORTS_PRIMITIVE_GROUPS[83]:=', 1)[1].split(';', 1)[0]
    assert '"Z", parameter:= 83' in cohorts and '[ 1, 2, 3, 4 ]' in cohorts
    assert '"A", parameter:= 83' in cohorts and '[ 5, 6 ]' in cohorts
    implementation = files['lib/primitiv.gi']
    assert 'a subgroup of AGL(1,p) of order p*<d>, p prime' in implementation
    assert 'return PGPrime(desc[2])(deg,nr)' in implementation
    assert 'return PGAlt(deg,nr)' in implementation and 'return PGSym(deg,nr)' in implementation
    docs = files['lib/primitiv.gd']
    assert 'all  primitive  permutation groups of  degree' in docs and '8192' in docs
    root = next(g for g in range(2, 83) if len({pow(g, k, 83) for k in range(82)}) == 82)
    affine = []
    for d in (1, 2, 41, 82):
        multiplier = pow(root, 82 // d, 83)
        scalars = sorted({pow(multiplier, k, 83) for k in range(d)})
        assert len(scalars) == d and all(x for x in scalars)
        affine.append({'complement_order': d, 'generator_multiplier': multiplier,
                       'multipliers': scalars, 'group_order': 83 * d})
    return {'commit': COMMIT, 'entries': entries, 'affine_orders': [83 * entry[1] for entry in entries[:4]],
            'primitive_root': root, 'affine_subgroups': affine,
            'cohort_excerpt': cohorts.strip(), 'source_receipt_sha256': sha(folder / 'receipt.json'),
            'documentation_scope': 'Claims all primitive groups degree<8192, up to conjugacy; external classification trusted, NOT independently re-proved.',
            'believed_complete_phrase_in_pinned_docs': 'believed to be complete' in docs,
            'foreign_code_executed': False}


def window_cases():
    records = []
    for i in range(64):
        rng = random.Random(SEED + i)
        n = 5 if i < 32 else 7
        deck = tuple(rng.sample(range(n), n))
        operations = [tuple(rng.sample(range(n), n)) for _ in range(3)]
        left = [rng.randrange(3) for _ in range(rng.randrange(6, 14))]
        right = [rng.randrange(3) for _ in range(rng.randrange(6, 14))]
        common = [rng.randrange(3) for _ in range(32)]
        ga, gb = a.history(operations, left), a.history(operations, right)
        mapping = a.compose(a.compose(a.compose(deck, gb), a.inverse(ga)), a.inverse(deck))
        # Freeze mapping before generating either common-word output/suffix.
        first = a.outputs(a.compose(deck, ga), operations, common)
        second = a.outputs(a.compose(deck, gb), operations, common)
        assert [mapping[c] for c in first] == second
        assert check.inverse_outputs(deck, operations, left + common)[len(left):] == first
        assert check.inverse_outputs(deck, operations, right + common)[len(right):] == second
        records.append({'index': i, 'n': n, 'deck': deck, 'operations': operations,
                        'left_history': left, 'right_history': right, 'common_word': common,
                        'frozen_action': mapping, 'left_output': first, 'right_output': second,
                        'prediction_count_second_half': 16, 'key_sha256': digest({'deck': deck, 'operations': operations})})
    return records


def group_cases():
    records = []
    for i in range(31):
        rng = random.Random(SEED + 100 + i)
        n = 5 if i % 2 else 7
        if i % 3 == 0:
            generators = [tuple(rng.sample(range(n - 1), n - 1) + [n - 1]) for _ in range(2)]
        elif i % 3 == 1:
            generators = [tuple((x + 1) % n for x in range(n))]
        else:
            generators = [tuple(rng.sample(range(n), n)) for _ in range(2)]
        group = a.close_group(generators)
        orbits = a.orbits(group)
        word = [rng.randrange(len(generators)) for _ in range(128)]
        walk = a.outputs(tuple(range(n)), generators, word)
        assert set(walk) <= set(orbits[0])
        records.append({'index': i, 'n': n, 'generators': generators, 'order': len(group),
                        'group_sha256': digest(group), 'orbits': orbits, 'transitive': len(orbits) == 1,
                        'walk_selectors': word, 'walk_output': walk})
    # GL(3,2) on its seven nonzero binary vectors: rotate coordinates + shear.
    cycle = tuple((((v << 1) & 7) | (v >> 2)) - 1 for v in range(1, 8))
    shear = tuple((v ^ ((v & 2) >> 1)) - 1 for v in range(1, 8))
    group = a.close_group([cycle, shear])
    assert len(group) == 168 and a.orbits(group) == [list(range(7))]
    assert 7 * 6 < len(group) < math.factorial(7) // 2
    word = [random.Random(SEED + 131 + j).randrange(2) for j in range(128)]
    walk = a.outputs(tuple(range(7)), [cycle, shear], word)
    records.append({'index': 31, 'n': 7, 'generators': [cycle, shear], 'order': len(group),
                    'group_sha256': digest(group), 'orbits': a.orbits(group), 'transitive': True,
                    'walk_selectors': word, 'walk_output': walk,
                    'role': 'Prime-degree7 NON-affine group not containing A7; do not generalize83classification.'})
    return records


def negative_cases():
    resets, homophones = [], []
    n = 5
    shift = tuple((x + 1) % n for x in range(n))
    double = tuple((x + 2) % n for x in range(n))
    for i in range(16):
        deck = tuple(random.Random(SEED + 200 + i).sample(range(n), n))
        transposition = (1, 0, 2, 3, 4)
        other = a.compose(deck, transposition)
        left = a.outputs(deck, [shift], [0] * n)
        right = a.outputs(other, [shift], [0] * n)
        mapping = tuple(right[left.index(c)] for c in range(n))
        position_action = a.compose(a.compose(a.inverse(deck), mapping), deck)
        translations = [tuple((x + j) % n for x in range(n)) for j in range(n)]
        assert position_action not in translations
        resets.append({'index': i, 'deck_left': deck, 'deck_right': other,
                       'left_output': left, 'right_output': right, 'raw_action': mapping,
                       'position_action': position_action, 'common_reset': False,
                       'outside_shared_cyclic_group': True})
        first, second = [0] * 6, [0] * 5 + [1]
        left = a.outputs(deck, [shift, double], first)
        right = a.outputs(deck, [shift, double], second)
        assert left[0] == left[5] and right[0] != right[5]
        homophones.append({'index': i, 'deck': deck, 'operations': [shift, double],
                           'selector_left': first, 'selector_right': second, 'character_left': 'aaaaaa',
                           'character_right': 'aaaaaa', 'left_output': left, 'right_output': right,
                           'no_constant_function_witness': [0, 5]})
    return {'different_resets': resets, 'homophonic_selector_inequality': homophones}


def symmetric_generation():
    n = 83
    swap = tuple([1, 0] + list(range(2, n)))
    conjugates = []
    for j in range(n - 1):
        forward = tuple((x + j) % n for x in range(n))
        backward = tuple((x - j) % n for x in range(n))
        permutation = a.compose(a.compose(forward, swap), backward)
        expected = list(range(n))
        expected[j], expected[j + 1] = expected[j + 1], expected[j]
        assert permutation == tuple(expected)
        conjugates.append(list(permutation))
    factors = []
    for i in range(64):
        target = random.Random(SEED + 300 + i).sample(range(n), n)
        word = a.factor_adjacent(target)
        state = list(range(n))
        for j in word:
            state[j], state[j + 1] = state[j + 1], state[j]
        assert state == target
        factors.append({'index': i, 'permutation': target, 'adjacent_swap_word': word,
                        'word_length': len(word), 'permutation_sha256': digest(target)})
    return {'cycle': list(range(1, n)) + [0], 'swap': list(swap),
            'adjacent_conjugates': conjugates, 'factorizations': factors,
            'boundary': 'Constructive S83 generation; NOT evidence of complicated recipe, key, plaintext or authorship.'}


def relations(corpus):
    result = []
    for left, i, right, j, length in WINDOWS:
        pairs = sorted(set(zip(corpus[left][i:i + length], corpus[right][j:j + length])))
        mapping = dict(pairs)
        assert len(mapping) == len(pairs) and len(set(mapping.values())) == len(mapping)
        result.append([list(pair) for pair in pairs])
    return result


def invariances(corpus):
    original = relations(corpus)
    records = []
    for i in range(16):
        permutation = random.Random(SEED + 400 + i).sample(range(83), 83)
        raw = {name: [permutation[c] for c in corpus[name]] for name in NAMES}
        expected = [sorted([[permutation[x], permutation[y]] for x, y in row]) for row in original]
        assert relations(raw) == expected
        assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
        records.append({'index': i, 'raw_sha256': digest(raw), 'permutation_sha256': digest(permutation),
                        'conjugated_relations_sha256': digest(expected), 'equivariant': True})
    return records


def main():
    output = ROOT / 'results/prime_degree_group.json'
    assert not output.exists(), 'Preserve original N35 audit result'
    sources = source_audit()
    windows, groups, negatives, symmetric = window_cases(), group_cases(), negative_cases(), symmetric_generation()
    print('Preflight passed:64frozen action cases/32closures/32negative cases/82conjugates/64factorizations', flush=True)
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    assert set(sum(corpus.values(), [])) == set(range(83))
    dependency_path = ROOT / 'results/prime_degree_group_dependency.json'
    dependency = json.loads(dependency_path.read_text())
    for path, expected in dependency['hashes'].items():
        assert sha(ROOT / path) == expected
    assert dependency['windows'] == [list(w) for w in WINDOWS]
    assert dependency['result']['status'] == 'EXCLUSION_VERIFIED' and dependency['result']['slope_triples_examined'] == 551368
    paths = (ROOT / 'data/corpus.json', HERE / 'PROTOCOL.md', Path(__file__), HERE / 'algebra.py', HERE / 'check.py', HERE / 'test_engine.py',
             HERE / 'prepare.py', HERE / 'dependency_check.py', dependency_path, HERE / 'resources/receipt.json')
    report = {'schema': 'eyes-prime-degree-group-v1', 'seed': SEED, 'coordinates': 'zero-based,header-inclusive,half-open',
              'analysis_symbols_loaded': 1036, 'observed_alphabet': list(range(83)), 'windows': [list(w) for w in WINDOWS],
              'relations': relations(corpus), 'sources': sources, 'window_cases': windows, 'group_cases': groups,
              'negative_cases': negatives, 'symmetric_generation': symmetric, 'global_invariances': invariances(corpus),
              'N04_dependency_sha256': sha(dependency_path), 'key_fits': 0, 'plaintext_fits': 0,
              'status': 'CONDITIONAL_CONTAINS_A83', 'selector_word_equalities_established': False,
              'classification_completeness_independently_proved': False,
              'premises': ['Ordinary83distinct-card deck with common reset and fixed selector permutations.',
                           'All THREEspecified pairs are identical selector words,not merely raw isomorphs or homophonic plaintext.',
                           'Trust pinned external primitive-group classification completeness and semantics.',
                           'Use independently rechecked N04common conjugate affine exclusion for unchanged relations.'],
              'conclusion': 'IF all premises hold, generated group is A83 or S83. No actual cipher/key/plaintext identified.',
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in paths},
              'run_status': 'finished;independent audit pending'}
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('Conditional result only; selector-word premises NOT established; source classification externally trusted')
    print('Report SHA256:', sha(output))


if __name__ == '__main__':
    main()
