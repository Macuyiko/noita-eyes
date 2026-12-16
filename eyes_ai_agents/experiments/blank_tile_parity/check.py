"""Independent occurrence-list census and inverse-position fixture replay."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def digest(o):
    return hashlib.sha256(json.dumps(o, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def check_census(row, h, saved, rename=None):
    occurrences = {}
    for value in set(row[h:]):
        occurrences[value] = [i for i in range(h, len(row)) if row[i] == value]
    pairs = []
    for value, indices in occurrences.items():
        for s, t in zip(indices, indices[1:]):
            pairs.append({'value': rename[value] if rename else value, 's': s, 't': t, 'gap': t-s})
    pairs.sort(key=lambda pair: pair['t'])
    bad = [p for p in pairs if (p['s'] & 1) == (p['t'] & 1)]
    assert pairs == saved['all_gaps']
    assert len(pairs) == saved['consecutive_repeat_pairs']
    assert len(bad) == saved['even_gap_pairs']
    assert (bad[0] if bad else None) == saved['first_failure']


def replay(fixture, rectangular):
    # Inverse tile->vertex map, rather than producer's mutable vertex->tile board.
    pos = {tile: vertex for vertex, tile in enumerate(fixture['initial'])}
    assert len(pos) == len(fixture['initial'])
    for vertex, tile in zip(fixture['moves'], fixture['outputs'], strict=True):
        blank = pos[-1]
        assert tile != -1 and pos[tile] == vertex
        if rectangular:
            r0, c0 = divmod(blank, 12)
            r1, c1 = divmod(vertex, 12)
            assert abs(r0-r1)+abs(c0-c1) == 1
        else:
            assert vertex != blank and 0 <= vertex < 3
        pos[tile], pos[-1] = blank, vertex


def main():
    result = json.loads((HERE/'result.json').read_text(encoding='utf-8'))
    corpus = json.loads((ROOT/'data/corpus.json').read_text(encoding='utf-8'))
    assert result['corpus_sha256'] == sha(ROOT/'data/corpus.json')
    assert result['plan_sha256'] == sha(HERE/'PLAN.md')
    assert result['producer_sha256'] == sha(HERE/'run.py')
    assert len(result['fixtures']) == 16
    for fixture in result['fixtures']:
        assert sorted(fixture['initial']) == list(range(-1, 83))
        assert len(fixture['moves']) == len(fixture['outputs']) == 4096
        assert digest(fixture['initial']) == fixture['initial_key_sha256']
        replay(fixture, True)
        # Independent parity check, including every consecutive pair per tile.
        for tile in range(83):
            indices = [i for i, v in enumerate(fixture['outputs']) if v == tile]
            assert all((a & 1) != (b & 1) for a, b in zip(indices, indices[1:]))
    replay(result['triangle'], False)
    assert result['triangle']['outputs'] == [0, 1, 0]
    assert [case['h'] for case in result['cases']] == [0, 1]
    assert sum(len(corpus['full'][n]) for n in corpus['names']) == 1036
    for case in result['cases']:
        assert case['cells'] == 1036-9*case['h']
        assert case['status'] == 'REJECT_BIPARTITE_TILE_OUTPUT'
        for name in corpus['names']:
            check_census(corpus['full'][name], case['h'], case['panels'][name])
    assert len(result['controls']) == 16
    for control in result['controls']:
        key = control['key']
        assert sorted(key) == list(range(83)) and digest(key) == control['key_sha256']
        # Reconstruct every controlled trace; equality of occurrence lists gives
        # the independently checked census, not a statistical control score.
        for case in result['cases']:
            for name in corpus['names']:
                row = corpus['full'][name]
                mapped = [key[v] for v in row]
                saved = json.loads(json.dumps(case['panels'][name]))
                for p in saved['all_gaps']:
                    p['value'] = key[p['value']]
                if saved['first_failure']:
                    saved['first_failure']['value'] = key[saved['first_failure']['value']]
                check_census(mapped, case['h'], saved)
    receipt = {'status': 'PASS', 'result_sha256': sha(HERE/'result.json'),
               'checker_sha256': sha(Path(__file__)),
               'fixture_moves_checked': 16*4096+3,
               'case_even_gap_counts': [sum(p['even_gap_pairs'] for p in c['panels'].values()) for c in result['cases']]}
    (HERE/'check.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
