import hashlib
import itertools
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switched_symbol_classes.run import close, observations


def load(relative):
    return json.loads((ROOT / relative).read_bytes())


def main():
    corpus_file = 'data/corpus.json'
    policy_file = 'experiments/xgak_policy_closure/result.json'
    bounds_file = 'experiments/switched_reads/result.json'
    corpus, policy, bounds = map(load, (corpus_file, policy_file, bounds_file))
    rows = {name: corpus['full'][name][1:] for name in corpus['names']}
    groups = next(p['groups'] for p in policy['policies'] if p['name'] == 'full139')
    class_of = {tuple(cell): i for i, group in enumerate(groups) for cell in group}
    case, = bounds['policies']['full139']['conflicts']
    assert case['left'] == ['E4', 51, 98] and case['right'] == ['E5', 52, 99]
    comparisons = [(('E4', t - 1), ('E5', t)) for t in range(51, 98)]
    assert sum(map(len, rows.values())) == 1027
    slot_a = 83 * (1027 + len(rows))
    cases = []
    rejected = []
    for cover in case['covers']:
        selected = [class_of['E4', t - 1] for t in cover]
        for place, mask in itertools.product((25, 5, 1), range(0, 32, 2)):
            def gate(cell):
                name, t = cell
                assert t > 0
                return (mask >> (rows[name][t - 1] // place % 5)) & 1

            mismatch = [t for t in cover if gate(('E4', t - 1)) == gate(('E5', t))]
            if mismatch:
                rejected.append(dict(cover=cover, place=place, mask=mask, failing=mismatch))
                continue
            offset = gate(('E4', cover[0] - 1))
            for bits in itertools.product(range(2), repeat=3):
                partition = (0, *bits)
                labels = dict(zip(selected, partition))
                orientations = {t - 51: labels[class_of['E4', t - 1]] ^ gate(('E4', t - 1)) ^ offset
                                for t in cover}
                observed, anchors = observations(rows, 83, comparisons, orientations)
                watched = []
                for group in selected:
                    for cell in map(tuple, groups[group]):
                        node = observed(cell)
                        watched.append(node)
                        anchors.append((node, slot_a + (labels[group] ^ gate(cell) ^ offset)))
                merged = [group for i, group in enumerate(groups) if i not in selected]
                for bit in sorted(set(partition)):
                    merged.append([cell for g in selected if labels[g] == bit for cell in groups[g]])
                result = close(rows, merged, 83, anchors, watched)
                cases.append(dict(cover=cover, place=place, mask=mask, partition=partition, result=result))
            print(cover, place, mask, [c['result']['status'] for c in cases[-8:]], flush=True)
    dependencies = [ROOT / p for p in (corpus_file, policy_file, bounds_file,
                                        'experiments/switched_symbol_classes/run.py',
                                        'experiments/switched_slot_transport/run.py')]
    hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in [*dependencies, HERE / 'PLAN.md', HERE / 'run.py']}
    (HERE / 'result.json').write_text(json.dumps(dict(hashes=hashes, cases=cases, rejected=rejected),
                                               separators=(',', ':')) + '\n')


if __name__ == '__main__':
    main()
