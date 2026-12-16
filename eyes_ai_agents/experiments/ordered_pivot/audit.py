"""Independent position-state replay and certificate verification; no producer import."""
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def replay(word, initial, orientation):
    n = len(initial)
    positions = {card: pos for pos, card in enumerate(initial)}
    output = []
    for x in word:
        if x >= (n - 1) ** 2:
            output.append(n * n + x - (n - 1) ** 2)
            continue
        i, j = 1 + x // (n - 1), 1 + x % (n - 1)
        at = {pos: card for card, pos in positions.items()}
        first, second, pivot = at[i], at[j], at[0]
        output.append(first * n + second)
        if i == j:
            positions[first], positions[pivot] = 0, i
        elif orientation == 0:
            positions[first], positions[second], positions[pivot] = j, 0, i
        else:
            positions[first], positions[second], positions[pivot] = 0, i, j
    return output, [next(c for c, p in positions.items() if p == k) for k in range(n)]


def admissible(panels, a, b, orientation):
    # Coordinate partition sets instead of producer's per-adjacency digit scan.
    buckets = [set() for _ in range(9)]
    for symbol in range(83):
        slot = (a * symbol + b) % 83
        if slot < 81:
            coordinate = slot % 9 if orientation == 0 else slot // 9
            buckets[coordinate].add(symbol)
    observed = {(x, y) for row in panels.values() for x, y in zip(row, row[1:])}
    return all(not any((x, y) in observed for x in bucket for y in bucket)
               for bucket in buckets)


def main():
    result = json.loads((HERE / 'result.json').read_text())
    for relative, expected in result['hashes'].items():
        assert hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() == expected
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())
    full = corpus['full']
    panels = {name: row[1:] for name, row in full.items()}
    assert sum(map(len, full.values())) == 1036
    actual = result['actual']
    expected = set(itertools.product(range(1, 83), range(83), range(2)))
    assert not actual['survivors']
    seen = set()
    for a, b, orientation, witness in actual['failures']:
        assert (a, b, orientation) not in seen
        seen.add((a, b, orientation))
        name, pos, x, y, sx, sy, c = witness
        assert pos >= 1 and full[name][pos:pos + 2] == [x, y]
        assert sx == (a * x + b) % 83 and sy == (a * y + b) % 83
        assert max(sx, sy) < 81
        assert (sx % 9 == sy % 9 == c) if orientation == 0 else (sx // 9 == sy // 9 == c)
    assert seen == expected
    sources = json.loads((HERE / 'sources.json').read_text())
    checks = 0
    for source, control in zip(sources, result['controls'], strict=True):
        assert source['seed'] == control['seed']
        for name, word in source['words'].items():
            output, _ = replay(word, source['initial'], source['orientation'])
            bridge = source['bridge']
            slots = [9 * (x // 9) + bridge[x % 9] if x < 81 else x for x in output]
            encoded = [pow(source['decode_a'], -1, 83) * (x - source['decode_b']) % 83 for x in slots]
            assert encoded == source['panels'][name]
            assert len(encoded) == len(panels[name])
        survivors = [list(key) for key in sorted(expected)
                     if admissible(source['panels'], *key)]
        assert survivors == control['survivors']
        assert control['true_key'] in survivors
        checks += len(expected)
    # Three distinct doubles: at most two are auxiliary; a normal double
    # necessarily repeats either coordinate, irrespective of affine coding.
    assert result['negative_rejected'] == len(expected)
    audit = {'status': 'PASS', 'actual_certificates': len(seen),
             'independent_control_cases': checks, 'source_panels': len(sources) * 9,
             'result_sha256': hashlib.sha256((HERE / 'result.json').read_bytes()).hexdigest(),
             'auditor_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (HERE / 'audit.json').write_text(json.dumps(audit, indent=2) + '\n')
    print(json.dumps(audit))


if __name__ == '__main__':
    main()
