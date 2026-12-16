import hashlib
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def census(row, h):
    previous = {}
    gaps = []
    for t in range(h, len(row)):
        value = row[t]
        if value in previous:
            s = previous[value]
            gaps.append({'value': value, 's': s, 't': t, 'gap': t-s})
        previous[value] = t
    bad = [g for g in gaps if g['gap'] % 2 == 0]
    return {'consecutive_repeat_pairs': len(gaps), 'even_gap_pairs': len(bad),
            'first_failure': bad[0] if bad else None, 'all_gaps': gaps}


def main():
    fixtures = []
    # All physical fixtures are evaluated before opening the corpus.
    for seed in range(16):
        rng = random.Random(322000 + seed)
        initial = list(range(83)) + [-1]
        rng.shuffle(initial)
        board = initial[:]
        blank = board.index(-1)
        moves, outputs = [], []
        for _ in range(4096):
            r, c = divmod(blank, 12)
            neighbors = []
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                rr, cc = r+dr, c+dc
                if 0 <= rr < 7 and 0 <= cc < 12:
                    neighbors.append(12*rr+cc)
            target = rng.choice(neighbors)
            outputs.append(board[target])
            moves.append(target)
            board[blank], board[target] = board[target], board[blank]
            blank = target
        assert census(outputs, 0)['even_gap_pairs'] == 0
        fixtures.append({'seed': 322000+seed, 'initial': initial, 'moves': moves,
                         'outputs': outputs, 'initial_key_sha256': digest(initial)})
    triangle = {'initial': [-1, 0, 1], 'moves': [1, 2, 0], 'outputs': [0, 1, 0]}
    assert census(triangle['outputs'], 0)['even_gap_pairs'] == 1

    corpus_path = ROOT / 'data/corpus.json'
    corpus = json.loads(corpus_path.read_text(encoding='utf-8'))
    names, full = corpus['names'], corpus['full']
    assert len(names) == 9 and sum(map(len, full.values())) == 1036
    cases = []
    for h in (0, 1):
        panels = {name: census(full[name], h) for name in names}
        cases.append({'h': h, 'cells': sum(len(full[n])-h for n in names),
                      'panels': panels,
                      'status': 'REJECT_BIPARTITE_TILE_OUTPUT' if any(p['even_gap_pairs'] for p in panels.values()) else 'NO_PARITY_OBSTRUCTION'})
    controls = []
    for seed in range(16):
        key = list(range(83))
        random.Random(322100+seed).shuffle(key)
        for case in cases:
            for name in names:
                got = census([key[v] for v in full[name]], case['h'])
                expected = json.loads(json.dumps(case['panels'][name]))
                for g in expected['all_gaps']:
                    g['value'] = key[g['value']]
                if expected['first_failure'] is not None:
                    expected['first_failure']['value'] = key[expected['first_failure']['value']]
                assert got == expected
        controls.append({'seed': 322100+seed, 'key': key, 'key_sha256': digest(key)})
    result = {'schema': 'blank-tile-parity-v1', 'corpus_sha256': sha(corpus_path),
              'plan_sha256': sha(HERE/'PLAN.md'), 'producer_sha256': sha(Path(__file__)),
              'coordinates': 'raw zero-based header-inclusive half-open; pair s,t enclosing [s,t+1)',
              'fixtures': fixtures, 'triangle': triangle, 'cases': cases, 'controls': controls}
    (HERE/'result.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    for case in cases:
        print('h', case['h'], case['status'], 'even gaps', sum(p['even_gap_pairs'] for p in case['panels'].values()))
        print('E1 first:', case['panels']['E1']['first_failure'])


if __name__ == '__main__':
    main()
