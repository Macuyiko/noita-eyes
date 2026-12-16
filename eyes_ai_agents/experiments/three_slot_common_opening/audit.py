import hashlib
import itertools
import json
import re
from pathlib import Path


HERE = Path(__file__).resolve().parent
NAMES = ("E1", "W1", "E2")


def digest(body):
    return hashlib.sha256(body).hexdigest()


def load(path):
    raw = path.read_bytes()
    return json.loads(raw), digest(raw)


def transports(chart):
    size = 2 * len(chart) + 1
    result = []
    for actor, attach in enumerate(chart):
        head = 2 * actor + 1
        tail = head + 1
        assert len({head, tail, attach}) == 3
        position = list(range(size))
        position[head] = tail
        position[tail] = attach
        position[attach] = head
        result.append(position)
    return result


def read(row, root, moves):
    slots = {card: slot for slot, card in enumerate(root)}
    actors = []
    for card in row:
        head = slots[card]
        if head % 2 == 0:
            break
        actor = (head - 1) // 2
        actors.append(actor)
        move = moves[actor]
        slots = {label: move[slot] for label, slot in slots.items()}
    return actors, sorted(slots, key=slots.__getitem__)


def encode(actors, root, moves):
    slots = {card: slot for slot, card in enumerate(root)}
    result = []
    for actor in actors:
        head = 2 * actor + 1
        result.append(next(c for c, slot in slots.items() if slot == head))
        move = moves[actor]
        slots = {label: move[slot] for label, slot in slots.items()}
    return result


def network(moves, marks):
    size = len(moves[0])
    tuples = set(itertools.permutations(range(size), marks))
    forward = [set() for _ in range(marks + 1)]
    for state in tuples:
        for actor, move in enumerate(moves):
            head = 2 * actor + 1
            mode = state.index(head) + 1 if head in state else 0
            forward[mode].add((state, tuple(move[slot] for slot in state)))
    reverse = [{(b, a) for a, b in edges} for edges in forward]
    return tuples, forward, reverse


def cut_domain(rows, cut, labels, net):
    initial, forward, reverse = net
    mode = {c: j + 1 for j, c in enumerate(labels)}

    def propagate(path, edges):
        possible = initial
        for card in path:
            possible = {b for a, b in edges[mode.get(card, 0)] if a in possible}
        return possible

    result = propagate(rows[0][:cut], forward)
    for row in rows:
        result &= propagate(row[cut:][::-1], reverse)
    return result


def main():
    corpus, raw_hash = load(HERE.parents[1] / 'data/corpus.json')
    names = corpus['full']
    assert sum(map(len, names.values())) == 1036
    first, first_hash = load(HERE / 'result.json')
    centre, centre_hash = load(HERE / 'centre.json')
    marked, marked_hash = load(HERE / 'marked.json')
    guided, _ = load(HERE / 'guided.json')
    receipts = (first, centre, marked, guided)
    for receipt, code in zip(receipts, ('run.py', 'centre_baseline.py', 'marked.py', 'guided.py')):
        assert receipt['corpus_sha256'] == raw_hash
        assert receipt['code_sha256'] == digest((HERE / code).read_bytes())
    assert centre['prior_sha256'] == marked['prior_sha256'] == first_hash
    assert guided['sources'] == dict(zip(('result.json', 'centre.json', 'marked.json'),
                                         (first_hash, centre_hash, marked_hash)))
    assert guided['centre_code_sha256'] == digest((HERE / 'centre.py').read_bytes())
    old, old_hash = load(HERE.parent / 'three_slot_common_components' / 'pair.json')
    chart = first['chart']
    old = old['fits']['first']
    assert first['pair_sha256'] == old_hash and old['chart'] == chart
    moves = transports(chart)
    headers = [names[name] for name in NAMES]
    old_paths = [read(row, old['deck'], moves)[0] for row in headers]
    assert list(map(len, old_paths)) == first['pair_raw0'] == [99, 103, 26]
    body = [row[1:] for row in headers]
    for name, row, actors in zip(NAMES[:2], headers, old_paths):
        assert actors == old['words'][name]
        new = read(row[:1], old['deck'], moves)[1]
        assert [len(read(r, new, moves)[0]) for r in body] == first['pair_body_root'][name]

    plant = first['plant']
    control = [encode(word, plant['deck'], moves) for word in plant['heads']]
    kinds = dict(eyes=body, plant=control)
    cut = marked['cut']
    assert cut == 24 and list(map(len, control)) == list(map(len, body)) == [98, 102, 117]
    for i, j in itertools.combinations(range(3), 2):
        def shared(rows):
            return next(k for k, (a, b) in enumerate(zip(rows[i], rows[j])) if a != b)
        assert shared(control) == shared(body) == cut
    starts = {}
    for receipt in (first, centre, guided):
        for case in receipt['cases']:
            rows = kinds[case['kind']]
            sample = [row[:case['depth']] for row in rows]
            assert digest(json.dumps(sample).encode()) == case.get('data_sha256', case.get('prefix_sha256'))
            log = (HERE / (case['label'] + '.log')).read_bytes()
            assert digest(log) == case['log_sha256']
            log = log.decode().replace('\r\n', '\n')
            for key in ('status', 'conflicts', 'branches'):
                assert re.search(rf'(?m)^{key}: {case[key]}$', log)
            start = re.search(r'Starting search at ([\d.]+)s with 16 workers', log)
            starts[case['label']] = float(start[1]) if start else None
            if 'deck' not in case:
                continue
            assert sorted(case['deck']) == list(range(83))
            assert [read(row, case['deck'], moves)[0] for row in sample] == case['heads']
            assert all(len(word) == case['depth'] for word in case['heads'])
            fail = []
            for row in rows:
                extent = len(read(row, case['deck'], moves)[0])
                fail.append(extent + 1 if extent < len(row) else None)
            assert fail == case['first_unreadable_raw']
            if 'pivot_deck' in case:
                assert read(rows[0][:cut], case['deck'], moves)[1] == case['pivot_deck']
            if 'supported_labels' in case:
                labels = set(c for row in sample for c in row)
                assert len(labels) == case['supported_labels']
                deck = case['pivot_deck']
                support = marked['cases'][case['kind']]
                assert all(deck.index(c) in support['single'][str(c)] for c in labels)
                pairs = [p for p in support['pairs'] if set(p['labels']) <= labels]
                assert len(pairs) == case['supported_pairs']
                assert all([deck.index(c) for c in p['labels']] in p['positions'] for p in pairs)

    single_net, pair_net = (network(moves, k) for k in (1, 2))
    known = read(control[0][:cut], plant['deck'], moves)[1]
    totals = {}
    for kind, rows in kinds.items():
        case = marked['cases'][kind]
        slots = {int(k): set(v) for k, v in case['single'].items()}
        assert slots.keys() == {card for row in rows for card in row}
        for card, values in slots.items():
            assert cut_domain(rows, cut, (card,), single_net) == {(i,) for i in values}
        chosen = sorted(itertools.combinations(sorted(slots), 2),
                        key=lambda pair: (len(slots[pair[0]]) * len(slots[pair[1]]), pair))[:24]
        assert chosen == [tuple(p['labels']) for p in case['pairs']]
        deck = {int(k): v for k, v in case['gate']['cut_slots'].items()}
        assert deck.keys() == slots.keys() and len(set(deck.values())) == len(deck)
        assert all(p in slots[c] for c, p in deck.items())
        removed = 0
        for ix, record in enumerate(case['pairs']):
            a, b = record['labels']
            legal = set(map(tuple, record['positions']))
            cartesian = {(i, j) for i, j in itertools.product(slots[a], slots[b]) if i != j}
            assert legal <= cartesian and len(cartesian) == record['single_product']
            assert (deck[a], deck[b]) in legal
            if kind == 'plant':
                assert (known.index(a), known.index(b)) in legal
            if ix in (0, 23):
                assert cut_domain(rows, cut, (a, b), pair_net) == legal
            removed += len(cartesian) - len(legal)
        if kind == 'plant':
            assert all(known.index(c) in domain for c, domain in slots.items())
        totals[kind] = dict(labels=len(slots), min_slots=min(map(len, slots.values())),
                            removed=removed, independently_replayed_pair_tables=2)
    assert (totals['plant']['removed'], totals['eyes']['removed']) == (4458, 4819)
    for receipt in (first, centre):
        assert receipt['tiny']['roots'] == 120
        assert 0 < receipt['tiny']['accepted'] < receipt['tiny']['cases']
    report = dict(corpus_sha256=raw_hash, audits=totals, starts=starts, pair_raw0=first['pair_raw0'],
                  tiny_checks=[first['tiny'], centre['tiny'], marked['tiny']])
    (HERE / 'audit.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
