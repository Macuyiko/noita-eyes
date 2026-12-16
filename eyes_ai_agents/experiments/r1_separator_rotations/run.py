"""Run the preregistered short-rotation separator grid."""
import gzip
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
from random import Random
import struct
import sys

from search import separation_trace, solve

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / 'r1_first_separators'
SHIFTS = (-2, -1, 1, 2)
POOLS = [list(range(i, i + 2)) for i in range(4, 62, 2)]
POOLS += [list(range(i, i + 3)) for i in range(62, 83, 3)]


def digest(value):
    return sha256(value).hexdigest()


def tiny_oracle(rows, root, steps):
    for row in rows:
        deck = root
        phase = 0
        previous = -1
        for card in row:
            if card in deck[:4]:
                expected = phase % 4
                if deck[expected] == previous:
                    expected = (expected + 1) % 4
                if deck[expected] != card:
                    return False
                shift = steps[phase % 2] % len(deck)
                deck = deck[shift:] + deck[:shift]
                phase = 0
            else:
                phase += 1
            previous = card
    return True


def tiny_check():
    rng = Random(1219000)
    decks = list(permutations(range(6)))
    compatible = 0
    for _ in range(80):
        steps = rng.choice(SHIFTS), rng.choice(SHIFTS)
        rows = []
        for _ in range(rng.randint(1, 3)):
            row = []
            for _ in range(rng.randint(3, 10)):
                row.append(rng.choice([c for c in range(6) if not row or row[-1] != c]))
            rows.append(row)
        expected = any(tiny_oracle(rows, root, steps) for root in decks)
        observed = solve(rows, steps, n=6, residues=False)
        assert observed['status'] == ('FIT' if expected else 'EXHAUSTED')
        if expected:
            compatible += 1
            assert tiny_oracle(rows, tuple(observed['deck']), steps)
    assert 0 < compatible < 80
    return dict(cases=80, compatible=compatible)


def plant(lengths, steps, seed):
    rng = Random(seed)
    root = rng.sample(range(83), 83)
    rows, paths, plaintext = [], [], []
    for length in lengths:
        deck = root
        row, path, plain = [], [], []
        phase = 0
        previous = -1
        for t in range(length):
            sep = rng.random() < 0.15
            rank = -1 if sep else rng.randrange(len(POOLS))
            pool = (0, 1, 2, 3) if sep else POOLS[rank]
            index = phase % len(pool)
            if deck[pool[index]] == previous:
                index = (index + 1) % len(pool)
            previous = deck[pool[index]]
            row.append(previous)
            plain.append(rank)
            if sep:
                shift = steps[phase % 2] % 83
                deck = deck[shift:] + deck[:shift]
                path.append(t)
                phase = 0
            else:
                phase += 1
        assert separation_trace(row, root, steps)[0] == path
        rows.append(row)
        paths.append(path)
        plaintext.append(plain)
    return dict(seed=seed, steps=steps, root=root, rows=rows, paths=paths,
                plaintext=plaintext)


def worker(job):
    sys.setrecursionlimit(3000)
    label, rows, steps, histories = job
    result = solve(rows, steps, first_histories=histories)
    if result['status'] == 'FIT':
        paths = [separation_trace(row, result['deck'], steps)[0] for row in rows]
        assert paths == result['separators']
        if histories is not None:
            assert tuple(p[0] if p else len(r) for p, r in zip(paths, rows)) in histories
    return dict(label=label, steps=steps, **result)


def target_inputs():
    source = (HERE.parent.parent / 'data' / 'corpus.json').read_bytes()
    data = json.loads(source)
    prior = json.loads((PRIOR / 'result.json').read_bytes())
    assert digest(source) == prior['corpus_sha256']
    rows = [data['full'][name] for name in data['names']]
    assert sum(map(len, rows)) == 1036
    inputs = []
    for offset in range(2):
        label = f'eyes_raw{offset}'
        table = gzip.decompress((PRIOR / f'{label}.i16.gz').read_bytes())
        assert digest(table) == prior['cases'][label]['table_sha256']
        histories = sorted({record[4:] for record in struct.iter_unpack('<13h', table)})
        inputs.append((label, [row[offset:] for row in rows], histories, digest(table)))
    return digest(source), inputs


def main():
    corpus, inputs = target_inputs()
    tiny = tiny_check()
    controls = [
        plant(list(map(len, inputs[0][1])), (+1, -1), 1219001),
        plant(list(map(len, inputs[1][1])), (-2, +1), 1219002),
    ]
    output = dict(corpus_sha256=corpus,
                  solver_sha256=digest((HERE / 'search.py').read_bytes()),
                  runner_sha256=digest(Path(__file__).read_bytes()),
                  first_table_sha256={label: sha for label, _, _, sha in inputs},
                  tiny=tiny, controls=controls, targets=[])

    def save():
        (HERE / 'result.json').write_text(json.dumps(output, indent=2) + '\n', encoding='utf-8')

    with ProcessPoolExecutor(max_workers=4) as pool:
        jobs = [(f"plant_{p['seed']}", p['rows'], p['steps'], None) for p in controls]
        for control, result in zip(controls, pool.map(worker, jobs)):
            control['search'] = result
            print(result['label'], result['status'], result['nodes'], flush=True)
        save()
        if any(p['search']['status'] != 'FIT' for p in controls):
            return
        jobs = [(label, rows, steps, histories) for label, rows, histories, _ in inputs
                for steps in product(SHIFTS, repeat=2)]
        for result in pool.map(worker, jobs):
            output['targets'].append(result)
            print(result['label'], result['steps'], result['status'], result['nodes'],
                  result['farthest'], flush=True)
            save()


if __name__ == '__main__':
    main()
