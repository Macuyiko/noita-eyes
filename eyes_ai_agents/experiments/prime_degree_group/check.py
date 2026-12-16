"""Independent N35 position-table, left-closure and source/result audit."""
import hashlib
import json
import math
import random
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
WINDOWS = [('E2', 39, 'E2', 74, 32), ('E4', 57, 'E5', 58, 33), ('E4', 68, 'W4', 71, 34)]
SEED = 2026102835
COMMIT = 'd156c77517883c8fc4f58d5e8f601a4bc9de8844'


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def positions_after(deck, operations, word):
    positions = [deck.index(c) for c in range(len(deck))]
    for s in word:
        inverse = [operations[s].index(i) for i in range(len(deck))]
        positions = [inverse[p] for p in positions]
    return positions


def inverse_outputs(deck, operations, word):
    n = len(deck)
    assert sorted(deck) == list(range(n)) and all(sorted(op) == list(range(n)) for op in operations)
    positions = [deck.index(c) for c in range(n)]
    inverses = [[op.index(i) for i in range(n)] for op in operations]
    outputs = []
    for s in word:
        positions = [inverses[s][p] for p in positions]
        outputs.append(positions.index(0))
    return outputs


def left_closure(generators):
    n = len(generators[0])
    pending = [tuple(range(n))]
    known = set(pending)
    while pending:
        p = pending.pop()
        for gen in generators:
            next_p = tuple(gen[p[x]] for x in range(n))
            if next_p not in known:
                known.add(next_p)
                pending.append(next_p)
                assert len(known) <= 5040
    # Inverses must be present; this also checks the group, not only a semigroup.
    for p in known:
        assert tuple(p.index(x) for x in range(n)) in known
    return sorted(known)


def orbit_partition(group):
    classes = {frozenset(g[x] for g in group) for x in range(len(group[0]))}
    return sorted([sorted(orbit) for orbit in classes])


def source_check(source):
    folder = HERE / 'resources'
    receipt_path = folder / 'receipt.json'
    receipt = json.loads(receipt_path.read_text())
    assert receipt['status'] == 'CACHED' and receipt['commit'] == COMMIT
    assert source['commit'] == COMMIT and source['source_receipt_sha256'] == sha(receipt_path)
    tree_bytes = (folder / 'tree.json').read_bytes()
    assert hashlib.sha256(tree_bytes).hexdigest() == receipt['tree']['sha256']
    tree = json.loads(tree_bytes)
    assert tree['sha'] == receipt['tree']['tree_sha'] and tree['truncated'] is False
    metadata = {r['path']: r for r in tree['tree']}
    files = {}
    for path, record in receipt['files'].items():
        data = (folder / record['cache']).read_bytes()
        assert len(data) == record['bytes'] == metadata[path]['size']
        assert hashlib.sha256(data).hexdigest() == record['sha256']
        blob = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
        assert blob == record['git_blob_sha1'] == metadata[path]['sha']
        assert f'/{COMMIT}/' in record['url']
        files[path] = data.decode('utf-8')
    # Parse only the flat quoted descriptions in degree83's literal list.
    match = re.search(r'PRIMGRP\[83\]\s*:=\s*\[(.*?)\];', files['data/gps1.g'], re.S)
    assert match
    descriptions = re.findall(r'\[\s*"([A-Za-z]+)"\s*(?:,\s*(\d+))?\s*\]', match.group(1))
    parsed = [[name, int(number)] if number else [name] for name, number in descriptions]
    expected = [['Prime', 1], ['Prime', 2], ['Prime', 41], ['Prime', 82], ['Alt'], ['Sym']]
    assert parsed == expected == source['entries']
    assert re.sub(r'\[[^\[\]]*\]|[\s,]', '', match.group(1)) == ''
    assert source['affine_orders'] == [83, 166, 3403, 6806]
    root = source['primitive_root']
    assert {pow(root, j, 83) for j in range(82)} == set(range(1, 83))
    assert all(83 % k for k in range(2, math.isqrt(83) + 1))
    for d, record in zip((1, 2, 41, 82), source['affine_subgroups']):
        multiplier = pow(root, 82 // d, 83)
        scalars = sorted(pow(multiplier, j, 83) for j in range(d))
        assert record == {'complement_order': d, 'generator_multiplier': multiplier,
                          'multipliers': scalars, 'group_order': 83 * d}
        assert len(set(scalars)) == d and all(a * b % 83 in scalars for a in scalars for b in scalars)
        assert all(pow(a, -1, 83) in scalars for a in scalars)
        # Every nonzero multiplier gives a bijection; images0,1 identify(a,b).
        assert all(len({(a * x) % 83 for x in range(83)}) == 83 for a in scalars)
    implementation = files['lib/primitiv.gi']
    for fragment in ('return PGAlt(deg,nr)', 'return PGSym(deg,nr)', 'return PGPrime(desc[2])(deg,nr)',
                     'a subgroup of AGL(1,p) of order p*<d>, p prime', 'Factorial(deg)/2', 'Factorial(deg)'):
        assert fragment in implementation
    cohorts = re.search(r'COHORTS_PRIMITIVE_GROUPS\[83\]\s*:=\s*(.*?);', files['lib/cohorts.grp'], re.S).group(1)
    assert source['cohort_excerpt'] == cohorts.strip()
    assert '[ 1, 2, 3, 4 ]' in cohorts and '[ 5, 6 ]' in cohorts
    assert '"Z", parameter:= 83' in cohorts and '"A", parameter:= 83' in cohorts
    docs = files['lib/primitiv.gd']
    assert 'all  primitive  permutation groups of  degree' in docs and '8192' in docs
    assert source['believed_complete_phrase_in_pinned_docs'] == ('believed to be complete' in docs)
    assert source['foreign_code_executed'] is False
    return {'source_files_checked': len(files), 'classification_entries': parsed,
            'classification_completeness': 'EXTERNALLY_TRUSTED_NOT_INDEPENDENTLY_PROVED'}


def window_check(records):
    assert len(records) == 64
    for i, record in enumerate(records):
        rng = random.Random(SEED + i)
        n = 5 if i < 32 else 7
        deck = rng.sample(range(n), n)
        operations = [rng.sample(range(n), n) for _ in range(3)]
        left = [rng.randrange(3) for _ in range(rng.randrange(6, 14))]
        right = [rng.randrange(3) for _ in range(rng.randrange(6, 14))]
        common = [rng.randrange(3) for _ in range(32)]
        assert record['index'] == i and record['n'] == n and record['deck'] == deck and record['operations'] == operations
        assert record['left_history'] == left and record['right_history'] == right and record['common_word'] == common
        assert record['key_sha256'] == digest({'deck': deck, 'operations': operations})
        pa, pb = positions_after(deck, operations, left), positions_after(deck, operations, right)
        # Same physical position at the two frozen states identifies the raw map.
        action = [pb.index(pa[c]) for c in range(n)]
        assert record['frozen_action'] == action
        first = inverse_outputs(deck, operations, left + common)[len(left):]
        second = inverse_outputs(deck, operations, right + common)[len(right):]
        assert record['left_output'] == first and record['right_output'] == second
        assert [action[c] for c in first] == second
        assert record['prediction_count_second_half'] == 16
    return {'frozen_actions': 64, 'predictions_second_half': 64 * 16}


def group_check(records):
    assert len(records) == 32
    nontransitive = 0
    for i, record in enumerate(records):
        assert record['index'] == i
        n = record['n']
        if i < 31:
            rng = random.Random(SEED + 100 + i)
            assert n == (5 if i % 2 else 7)
            if i % 3 == 0:
                generators = [rng.sample(range(n - 1), n - 1) + [n - 1] for _ in range(2)]
            elif i % 3 == 1:
                generators = [[(x + 1) % n for x in range(n)]]
            else:
                generators = [rng.sample(range(n), n) for _ in range(2)]
            word = [rng.randrange(len(generators)) for _ in range(128)]
        else:
            assert n == 7
            # Separate bit-coordinate formulation of the linear action.
            generators = [[], []]
            for v in range(1, 8):
                x, y, z = [(v >> k) & 1 for k in range(3)]
                generators[0].append(z + 2 * x + 4 * y - 1)
                generators[1].append((x ^ y) + 2 * y + 4 * z - 1)
            word = [random.Random(SEED + 131 + j).randrange(2) for j in range(128)]
        assert record['generators'] == generators and record['walk_selectors'] == word
        group = left_closure(generators)
        assert record['order'] == len(group) and record['group_sha256'] == digest(group)
        orbits = orbit_partition(group)
        assert record['orbits'] == orbits and record['transitive'] == (len(orbits) == 1)
        nontransitive += len(orbits) != 1
        output = inverse_outputs(list(range(n)), generators, word)
        assert record['walk_output'] == output and set(output) <= set(orbits[0])
        if len(set(output)) == n:
            assert len(orbits) == 1
    assert nontransitive > 0 and records[-1]['order'] == 168 and records[-1]['transitive']
    assert 42 < records[-1]['order'] < math.factorial(7) // 2
    return {'group_closures': 32, 'nontransitive_cases': nontransitive, 'degree7_exception_order': 168}


def negative_check(negative):
    assert len(negative['different_resets']) == len(negative['homophonic_selector_inequality']) == 16
    shift, double = [(x + 1) % 5 for x in range(5)], [(x + 2) % 5 for x in range(5)]
    for i, (reset, hom) in enumerate(zip(negative['different_resets'], negative['homophonic_selector_inequality'])):
        deck = random.Random(SEED + 200 + i).sample(range(5), 5)
        other = [deck[j] for j in (1, 0, 2, 3, 4)]
        assert reset['deck_left'] == deck and reset['deck_right'] == other
        first = inverse_outputs(deck, [shift], [0] * 5)
        second = inverse_outputs(other, [shift], [0] * 5)
        assert reset['left_output'] == first and reset['right_output'] == second
        raw_action = [second[first.index(c)] for c in range(5)]
        assert reset['raw_action'] == raw_action
        position_action = [deck.index(raw_action[deck[j]]) for j in range(5)]
        assert position_action == reset['position_action'] == [1, 0, 2, 3, 4]
        assert all(position_action != [(x + t) % 5 for x in range(5)] for t in range(5))
        assert reset['common_reset'] is False and reset['outside_shared_cyclic_group'] is True
        assert hom['index'] == reset['index'] == i and hom['deck'] == deck and hom['operations'] == [shift, double]
        assert hom['selector_left'] == [0] * 6 and hom['selector_right'] == [0] * 5 + [1]
        assert hom['character_left'] == hom['character_right'] == 'aaaaaa'
        first = inverse_outputs(deck, [shift, double], hom['selector_left'])
        second = inverse_outputs(deck, [shift, double], hom['selector_right'])
        assert hom['left_output'] == first and hom['right_output'] == second
        x, y = hom['no_constant_function_witness']
        assert first[x] == first[y] and second[x] != second[y]
    return {'different_reset_negatives': 16, 'homophonic_word_negatives': 16}


def symmetric_check(record):
    cycle, swap = record['cycle'], record['swap']
    assert cycle == list(range(1, 83)) + [0] and swap == [1, 0] + list(range(2, 83))
    assert len(record['adjacent_conjugates']) == 82
    for j, permutation in enumerate(record['adjacent_conjugates']):
        # Apply inverse cycle, swap, forward cycle to each point independently.
        actual = []
        for x in range(83):
            value = (x - j) % 83
            value = swap[value]
            actual.append((value + j) % 83)
        expected = list(range(83))
        expected[j], expected[j + 1] = expected[j + 1], expected[j]
        assert actual == permutation == expected
    assert len(record['factorizations']) == 64
    for i, case in enumerate(record['factorizations']):
        target = random.Random(SEED + 300 + i).sample(range(83), 83)
        assert case['index'] == i and case['permutation'] == target and case['permutation_sha256'] == digest(target)
        word = case['adjacent_swap_word']
        assert case['word_length'] == len(word) <= 83 * 82 // 2
        # Reverse the certificate to sort the proposed target to identity.
        state = target.copy()
        for at in reversed(word):
            assert 0 <= at < 82
            state[at], state[at + 1] = state[at + 1], state[at]
        assert state == list(range(83))
    return {'adjacent_conjugates': 82, 'full_degree83_factorizations': 64}


def relation_edges(corpus):
    result = []
    for left, i, right, j, length in WINDOWS:
        forward, reverse = {}, {}
        for k in range(length):
            x, y = corpus[left][i + k], corpus[right][j + k]
            assert x not in forward or forward[x] == y
            assert y not in reverse or reverse[y] == x
            forward[x], reverse[y] = y, x
        result.append([[x, forward[x]] for x in sorted(forward)])
    return result


def main():
    path = ROOT / 'results/prime_degree_group.json'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-prime-degree-group-v1' and report['seed'] == SEED
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['analysis_symbols_loaded'] == 1036 and report['windows'] == [list(w) for w in WINDOWS]
    assert report['key_fits'] == report['plaintext_fits'] == 0
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    assert report['hashes']['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    data = json.loads((ROOT / 'data/corpus.json').read_text())
    assert data['schema'] == 'eyes-full-ciphertext-v1'
    corpus = data['full']
    assert tuple(len(corpus[n]) for n in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    assert sorted(set(sum(corpus.values(), []))) == report['observed_alphabet'] == list(range(83))
    assert report['relations'] == relation_edges(corpus)
    audit = {'schema': 'eyes-prime-degree-group-audit-v1', 'report_sha256': sha(path), 'checker_sha256': sha(Path(__file__)),
             'sources': source_check(report['sources']), 'window_checks': window_check(report['window_cases']),
             'group_checks': group_check(report['group_cases']), 'negative_checks': negative_check(report['negative_cases']),
             'symmetric_checks': symmetric_check(report['symmetric_generation'])}
    dependency_path = ROOT / 'results/prime_degree_group_dependency.json'
    assert report['N04_dependency_sha256'] == sha(dependency_path)
    dependency = json.loads(dependency_path.read_text())
    assert dependency['windows'] == [list(w) for w in WINDOWS]
    for relative, expected in dependency['hashes'].items():
        assert sha(ROOT / relative) == expected
    outcome = dependency['result']
    assert outcome['status'] == 'EXCLUSION_VERIFIED' and outcome['slope_triples_examined'] == 82 ** 3
    assert outcome['component_size'] == 68 and outcome['cycle_equations'] == 15
    assert outcome['rejection_counts'] == {'rank_two_inconsistent': 551368, 'main_component_unsettled': 0}
    assert dependency['hashes']['results/exact_affine_pruned.json'] == 'c41fcf18c6ef7d5c40b1ad1c32d0d57064d4ba5905b8509469eb033348f8338a'
    assert dependency['hashes']['results/exact_affine_pruned_audit.json'] == '65f18caea5e0cbbf6bff71504cc813256c271e05a6bf6c62a9ef37586e109b2c'
    assert len(report['global_invariances']) == 16
    for i, case in enumerate(report['global_invariances']):
        perm = random.Random(SEED + 400 + i).sample(range(83), 83)
        raw = {name: [perm[c] for c in corpus[name]] for name in NAMES}
        expected = [sorted([[perm[x], perm[y]] for x, y in row]) for row in report['relations']]
        assert expected == relation_edges(raw)
        assert case == {'index': i, 'raw_sha256': digest(raw), 'permutation_sha256': digest(perm),
                        'conjugated_relations_sha256': digest(expected), 'equivariant': True}
    assert report['status'] == 'CONDITIONAL_CONTAINS_A83'
    assert report['selector_word_equalities_established'] is False
    assert report['classification_completeness_independently_proved'] is False
    assert report['run_status'] == 'finished;independent audit pending'
    audit['N04_dependency_sha256'] = sha(dependency_path)
    audit['invariance_checks'] = 16
    audit['result'] = 'CONDITIONAL_DEDUCTION_VERIFIED_WITH_EXTERNAL_CLASSIFICATION_TRUST'
    audit['boundary'] = 'Identical selector-window words/model NOT established; no Noita key/plaintext/solution.'
    output = ROOT / 'results/prime_degree_group_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS: independent source/position-table/left-closure/negative/generation/dependency/invariance checks')
    print(audit['result'])
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
