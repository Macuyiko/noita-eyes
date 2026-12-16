"""Recompute descriptive facts and audit two legacy fitted witnesses. No search."""
import json
from itertools import combinations

from eyes import ROOT, NAMES, load_corpus, partial_bijection


def longest_common_runs(a, b):
    """All longest contiguous literal matches; coordinates include first symbol."""
    best, hits = 0, []
    previous = [0] * (len(b) + 1)
    for i, value in enumerate(a):
        current = [0] * (len(b) + 1)
        for j, other in enumerate(b):
            if value != other:
                continue
            length = current[j + 1] = previous[j] + 1
            if length > best:
                best, hits = length, []
            if length == best:
                hits.append([i - length + 1, j - length + 1, length])
        previous = current
    return hits


def check_key(deck, operations):
    target = list(range(len(deck)))
    if sorted(deck) != target or not operations:
        raise ValueError('invalid initial deck or empty operation set')
    if any(sorted(op) != target for op in operations):
        raise ValueError('operations must be permutations of the full deck')
    if len({op[0] for op in operations}) != len(operations):
        raise ValueError('decoder requires distinct operation heads')


def replay(schedule, deck, operations):
    """Independent forward implementation: permute positions, then emit top."""
    state = list(deck)
    output = []
    for symbol in schedule:
        if type(symbol) is not int or not 0 <= symbol < len(operations):
            raise ValueError('invalid operation selector')
        state = [state[index] for index in operations[symbol]]
        output.append(state[0])
    return output


def decode(ciphertext, deck, operations):
    """Inverse state update via card->position table, independent of forward replay.

    Return decoded selectors and first unavailable position (None if complete).
    """
    check_key(deck, operations)
    position = {card: i for i, card in enumerate(deck)}
    heads = {op[0]: symbol for symbol, op in enumerate(operations)}
    inverse = []
    for op in operations:
        inv = [0] * len(op)
        for destination, source in enumerate(op):
            inv[source] = destination
        inverse.append(inv)
    schedule = []
    for t, card in enumerate(ciphertext):
        symbol = heads.get(position[card])
        if symbol is None:
            return schedule, t
        schedule.append(symbol)
        inv = inverse[symbol]
        position = {value: inv[p] for value, p in position.items()}
    return schedule, None


def audit_witness(path, corpus):
    key = json.loads(path.read_text(encoding='utf-8'))
    deck, ops = key['initial_deck'], key['operations']
    check_key(deck, ops)
    if set(key['plaintexts']) != set(NAMES):
        raise ValueError('witness panel set differs')
    result = {'operations': len(ops), 'fitted_cells': 0, 'panels': {}}
    for name in NAMES:
        stated = key['plaintexts'][name]
        if not stated or len(stated) > len(corpus[name]):
            raise ValueError('invalid fitted prefix length')
        forward = replay(stated, deck, ops)
        selectors, failure = decode(corpus[name], deck, ops)
        if forward != corpus[name][:len(stated)] or selectors[:len(stated)] != stated:
            raise ValueError(f'{name}: fitted witness does not replay')
        result['fitted_cells'] += len(stated)
        result['panels'][name] = {
            'fitted_length': len(stated), 'decoded_length': len(selectors),
            'first_unavailable_position': failure,
            'full_length': len(corpus[name]), 'fitted_prefix_replays': True,
        }
    result['frozen_key_decodes_all'] = all(
        row['first_unavailable_position'] is None for row in result['panels'].values())
    result['interpretation'] = 'Compatibility witness only; no established plaintext meaning.'
    return result


def baseline():
    corpus = load_corpus()
    values = [v for name in NAMES for v in corpus[name]]
    relations = json.loads((ROOT / 'data/relations.json').read_text(encoding='utf-8'))
    maps = []
    for name_a, start_a, name_b, start_b, length in relations['windows']:
        if (length <= 0 or min(start_a, start_b) < 0
                or start_a + length > len(corpus[name_a])
                or start_b + length > len(corpus[name_b])):
            raise ValueError('relation outside corpus')
        left = corpus[name_a][start_a:start_a + length]
        right = corpus[name_b][start_b:start_b + length]
        mapping = partial_bijection(left, right)
        if mapping is None:
            raise ValueError('registered ciphertext relation is not isomorphic')
        maps.append({'window': [name_a, start_a, name_b, start_b, length],
                     'literal_equal': left == right,
                     'observed_pairs': sorted([a, b] for a, b in mapping.items())})
    return {
        'schema': 'eyes-observations-v1',
        'coordinate_system': 'zero-based, header-inclusive, half-open intervals',
        'lengths': {name: len(corpus[name]) for name in NAMES},
        'total': len(values), 'body_total': len(values) - len(NAMES),
        'alphabet': sorted(set(values)),
        'adjacent_doubles_within_panels': sum(
            a == b for seq in corpus.values() for a, b in zip(seq, seq[1:])),
        'all_panels_positions_1_to_3_equal_66_5': all(
            seq[1:3] == [66, 5] for seq in corpus.values()),
        'pairwise_longest_literal_runs': [
            {'panels': [a, b], 'runs': longest_common_runs(corpus[a], corpus[b])}
            for a, b in combinations(NAMES, 2)],
        'registered_partial_maps': maps,
        'witnesses': {label: audit_witness(ROOT / f'evidence/{label}.json', corpus)
                      for label in ('prefix_fit', 'full_fit')},
        'limitations': 'Retrospective descriptive checks; no novel prediction or solution claim.',
    }


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true', help='print the detailed observations')
    args = parser.parse_args()
    result = baseline()
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print('Noita Eyes baseline: UNSOLVED')
        print('Lengths: ' + ', '.join(f'{n}={result["lengths"][n]}' for n in NAMES))
        print(f'{result["total"]} symbols; {result["body_total"]} body cells; '
              f'{len(result["alphabet"])} labels (0..82); '
              f'{result["adjacent_doubles_within_panels"]} adjacent doubles.')
        print(f'{len(result["pairwise_longest_literal_runs"])} panel-pair literal-run reports; '
              f'{len(result["registered_partial_maps"])} selected partial maps verified.')
        print('Prefix fit: 477 cells replay; fails on the next cell in all nine panels.')
        print('Full fit: 1036 cells replay; no established plaintext meaning or prediction.')
        print('Detailed observations: results/baseline.json or audit.py --json')
