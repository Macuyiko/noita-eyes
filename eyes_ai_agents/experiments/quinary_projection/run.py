"""N73 finite projection preflight and frozen full-corpus/control diagnostics."""
import gzip
import itertools
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from experiments.quinary_projection import engine as e, check as c


def bindings():
    paths = [HERE / name for name in ('PROTOCOL.md', 'engine.py', 'check.py', 'run.py')]
    paths += [ROOT / name for name in ('data/corpus.json', 'data/relations.json')]
    return {path.relative_to(ROOT).as_posix(): c.sha(path) for path in paths}


def corpus():
    assert c.sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert list(raw) == list(c.NAMES) and tuple(map(len, raw.values())) == c.LENGTHS
    return raw


def preflight():
    path = ROOT / 'results/quinary_projection_preflight.json'
    artifact = ROOT / 'results/quinary_projection_tiny.json.gz'
    assert not path.exists() and not artifact.exists()
    corpus()  # Shape and integrity only; target projections not evaluated yet.
    records = []
    for source in itertools.product(range(5), repeat=3):
        for f in itertools.permutations(range(5)):
            source, f = list(source), list(f)
            other = [f[x] for x in source]
            raw = e.assess(source, other)
            projected = e.assess([x % 2 for x in source], [x % 2 for x in other])
            condition = e.quotient_condition(raw['map'], 2)
            assert condition == projected['isomorphic']
            records.append({'source': source, 'permutation': f, 'raw': raw, 'projected': projected, 'fiber_condition': condition})
    summary = c.audit_tiny(records)
    positives = []
    for i in range(16):
        record = e.positive(i)
        c.validate_positive(record)
        assert e.assess(record['source'], record['counterpart'])['isomorphic']
        assert e.assess([x % 25 for x in record['source']], [x % 25 for x in record['counterpart']])['isomorphic']
        positives.append(record)
    artifact.write_bytes(gzip.compress(json.dumps(records, separators=(',', ':')).encode(), mtime=0))
    result = {'status': 'PASS_COMPLETE_TINY_QUOTIENT_AND_FULL_POSITIVE_SOUNDNESS_PREFLIGHT', 'hashes': bindings(),
              'tiny_artifact': artifact.relative_to(ROOT).as_posix(), 'tiny_sha256': c.sha(artifact), 'tiny_summary': summary,
              'positives': positives, 'negative_fixtures': c.negatives(),
              'explicit_counterexample': {'raw': e.assess([0, 25, 0], [0, 1, 0]), 'payload': e.assess([0, 0, 0], [0, 1, 0])}}
    path.write_text(json.dumps(result, indent=2) + '\n')
    print('PASS N73 preflight', c.sha(path), summary, flush=True)


def main():
    path = ROOT / 'results/quinary_projection.json'
    controls_path = ROOT / 'results/quinary_projection_controls.json.gz'
    assert not path.exists() and not controls_path.exists()
    pre_path = ROOT / 'results/quinary_projection_preflight.json'
    pre = json.loads(pre_path.read_text())
    assert pre['status'] == 'PASS_COMPLETE_TINY_QUOTIENT_AND_FULL_POSITIVE_SOUNDNESS_PREFLIGHT' and pre['hashes'] == bindings()
    assert c.sha(ROOT / pre['tiny_artifact']) == pre['tiny_sha256']
    raw = corpus()
    windows = json.loads((ROOT / 'data/relations.json').read_text())['windows']
    assert len(windows) == 12
    start = time.monotonic()
    actual = e.analyze(raw, windows)
    c.validate_analysis(raw, windows, actual)
    assert all(window['raw']['isomorphic'] for window in actual['windows'])
    controls, distribution, primary, adjacency = [], Counter(), Counter(), Counter()
    for i in range(1024):
        f = random.Random(e.seed('rename', i)).sample(range(83), 83)
        changed = {name: [f[x] for x in row] for name, row in raw.items()}
        c.validate_rename(raw, f, changed)
        analysis = e.analyze(changed, windows)
        c.validate_analysis(changed, windows, analysis)
        assert all(window['raw']['isomorphic'] for window in analysis['windows'])
        controls.append({'index': i, 'permutation': f, 'analysis': analysis})
        distribution[analysis['preserved_windows']] += 1
        primary[analysis['preserved_primary_windows']] += 1
        adjacency[analysis['total_payload_equal']] += 1
    controls_path.write_bytes(gzip.compress(json.dumps(controls, separators=(',', ':')).encode(), mtime=0))
    result = {'status': 'FINISHED_FIXED_QUINARY_PROJECTION_AUDIT_PENDING', 'scope': c.SCOPE.copy(),
              'hashes': bindings() | {pre_path.relative_to(ROOT).as_posix(): c.sha(pre_path), pre['tiny_artifact']: pre['tiny_sha256']},
              'actual': actual, 'controls_artifact': controls_path.relative_to(ROOT).as_posix(), 'controls_sha256': c.sha(controls_path),
              'dataset_window_checks': (1 + len(controls)) * len(windows),
              'control_summary': {'preserved_windows': dict(sorted(distribution.items())), 'preserved_primary_windows': dict(sorted(primary.items())),
                                  'adjacent_payload_equal': dict(sorted(adjacency.items()))},
              'producer_plus_inline_literal_checks_seconds': time.monotonic() - start}
    path.write_text(json.dumps(result, indent=2) + '\n')
    print('N73 result', c.sha(path), flush=True)
    print('actual preserved', actual['preserved_windows'], 'primary', actual['preserved_primary_windows'], 'adjacent payload', actual['total_payload_equal'])
    print('control summary', result['control_summary'], flush=True)


if __name__ == '__main__':
    preflight() if '--preflight' in sys.argv else main()
