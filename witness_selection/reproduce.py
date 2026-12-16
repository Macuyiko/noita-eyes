"""Reproduce the conditional GAK/equality-template contradiction.

Requires Python 3.10+ and ``pip install z3-solver``. Run ``python reproduce.py``.
The nine ciphertexts and audited body equality classes are in adjacent data.json.
Each template class gets its OWN symbol (maximum alphabet), and each message
gets its OWN arbitrary initial deck. No template inequalities are imposed.
Consequently UNSAT rules out smaller alphabets and shared/fixed decks too.

Body positions are 1-based; full-message position 1 is a separate marker.
data.json records the audited template source SHA-256.
"""

import argparse
import json
import time
from pathlib import Path

try:
    import z3
except ImportError as exc:
    raise SystemExit("Install the sole dependency: pip install z3-solver") from exc


def load_data():
    data = json.loads(Path(__file__).with_name('data.json').read_text(encoding='utf-8'))
    assert len(data['names']) == 9
    assert sum(len(row) for row in data['full'].values()) == 1036
    assert len(data['shared']) == 156
    return data


def solve(data, mode, horizon, seconds):
    started = time.monotonic()
    names = data['names']
    rows = {
        name: data['full'][name][0 if mode == 'full' else 1:][:horizon]
        for name in names
    }
    # The first trigram is NOT in the body template. Every marker has its own
    # class. Unlisted body cells are singleton classes.
    shared = {}
    for class_id, members in enumerate(data['shared']):
        for name, body_position in members:
            assert (name, body_position) not in shared
            shared[name, body_position] = class_id
    next_class = len(data['shared'])
    classes = {}
    for name, row in rows.items():
        sequence = []
        for offset in range(len(row)):
            body_position = offset if mode == 'full' else offset + 1
            class_id = None if mode == 'full' and offset == 0 else shared.get((name, body_position))
            if class_id is None:
                class_id = next_class
                next_class += 1
            sequence.append(class_id)
        classes[name] = sequence

    solver = z3.Solver()
    solver.set(timeout=max(1, round(seconds * 1000)))
    active = set(class_id for sequence in classes.values() for class_id in sequence)
    forward = {c: z3.Function(f'f_{c}', z3.IntSort(), z3.IntSort()) for c in active}
    inverse = {c: z3.Function(f'g_{c}', z3.IntSort(), z3.IntSort()) for c in active}
    initial = {}
    edges = {c: [] for c in active}
    for trace, name in enumerate(names):
        row = rows[name]
        last_use = {card: offset for offset, card in enumerate(row)}
        initial[name] = {card: z3.Int(f'init_{trace}_{card}') for card in last_use}
        for position in initial[name].values():
            solver.add(position >= 0, position < 83)
        solver.add(z3.Distinct(*initial[name].values()))
        previous = initial[name]
        for offset, (class_id, emitted) in enumerate(zip(classes[name], row)):
            current = {}
            for card, last in last_use.items():
                if last < offset:
                    continue
                old = previous[card]
                new = z3.Int(f'p_{trace}_{offset}_{card}')
                solver.add(new >= 0, new < 83)
                solver.add(new == forward[class_id](old))
                solver.add(old == inverse[class_id](new))
                edges[class_id].append((old, new))
                current[card] = new
            solver.add(current[emitted] == 0)
            previous = current

    status = solver.check()
    elapsed = time.monotonic() - started
    if status != z3.sat:
        return len(active), sum(map(len, rows.values())), str(status), elapsed, (
            solver.reason_unknown() if status == z3.unknown else ''
        )

    # A SAT result is checked by independently replaying completed 83-card
    # permutations. The constraints above use only partial permutations.
    model = solver.model()
    operations = {}
    for class_id, pairs in edges.items():
        observed = {}
        for old, new in pairs:
            a = model.eval(old).as_long()
            b = model.eval(new).as_long()
            assert a not in observed or observed[a] == b
            observed[a] = b
        assert len(set(observed.values())) == len(observed)
        unused_old = (i for i in range(83) if i not in observed)
        unused_new = (i for i in range(83) if i not in observed.values())
        observed.update(zip(unused_old, unused_new))
        operation = [0] * 83
        for old, new in observed.items():
            operation[new] = old
        operations[class_id] = operation
    for name in names:
        deck = [None] * 83
        for card, position in initial[name].items():
            deck[model.eval(position).as_long()] = card
        remainder = iter(card for card in range(83) if card not in initial[name])
        deck = [next(remainder) if card is None else card for card in deck]
        output = []
        for class_id in classes[name]:
            deck = [deck[index] for index in operations[class_id]]
            output.append(deck[0])
        assert output == rows[name], name
    return len(active), sum(map(len, rows.values())), 'sat', elapsed, 'replay verified'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=('full', 'body', 'both'), default='both')
    parser.add_argument('--horizons', default='1,8,13,16,40,80,90,91,92,137')
    parser.add_argument('--seconds', type=float, default=8,
                        help='per-horizon Z3 search limit (model build is extra)')
    args = parser.parse_args()
    data = load_data()
    horizons = sorted({int(value) for value in args.horizons.split(',')})
    if not horizons or horizons[0] < 1 or args.seconds <= 0:
        parser.error('horizons and seconds must be positive')
    print('template source SHA-256:', data['template_sha256'], flush=True)
    print('mode,horizon,positions,classes,status,elapsed_seconds,detail', flush=True)
    for mode in (('full', 'body') if args.mode == 'both' else (args.mode,)):
        for horizon in horizons:
            classes, positions, status, elapsed, detail = solve(data, mode, horizon, args.seconds)
            print(f'{mode},{horizon},{positions},{classes},{status},{elapsed:.2f},{detail}', flush=True)


if __name__ == '__main__':
    main()
