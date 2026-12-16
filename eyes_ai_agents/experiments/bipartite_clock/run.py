"""N67 bounded complete necessary graph decision with all proof gates first."""
import gzip
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from experiments.bipartite_clock import engine as e, inputs as inp, check as c


def integrity():
    path = ROOT / 'data/corpus.json'
    assert c.sha(path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw = json.loads(path.read_text())['full']
    raw = {name: raw[name] for name in inp.NAMES}
    assert tuple(map(len, raw.values())) == inp.LENGTHS
    return raw


def preflight():
    path = ROOT / 'results/bipartite_clock_preflight.json'
    assert not path.exists()
    integrity()
    result = {'graphs': [], 'small_clocks': [], 'budget_fixtures': [], 'negative_fixtures': c.negatives()}
    for i in range(128):
        n, a, b, masks = inp.graph_fixture(i)
        h = [set(e.bits(x)) for x in masks]
        assert (n, a, b, h) == c.graph_fixture(i)
        exact = c.oracle(h, a, b)
        decision = e.search(masks, a, b)
        assert decision == c.replay(h, a, b)
        assert (decision['status'] == 'SAT_NECESSARY_HOLE') == (exact['hole_count'] > 0)
        result['graphs'].append({'index': i, 'n': n, 'a': a, 'b': b, 'H': [sorted(s) for s in h], 'oracle': exact, 'decision': decision})
    for i in range(64):
        fixture = inp.positive(i, True)
        assert fixture == c.positive(i, True)
        given = c.verify_fixture(fixture)
        assessment = e.assess(c.prefix(fixture['raw']), fixture['n'], fixture['cap'])
        d = c.validate(c.prefix(fixture['raw']), assessment, fixture['n'], fixture['cap'])
        assert d['status'] == 'SAT_NECESSARY_HOLE'
        result['small_clocks'].append({'fixture': fixture, 'given_hole': given, 'assessment': assessment})
    for empty in (False, True):
        for limit in (0, 1, 7, 8):
            masks = inp.budget_graph(empty)
            decision = e.search(masks, 3, 3, limit)
            assert decision == c.replay(c.budget_graph(empty), 3, 3, limit)
            result['budget_fixtures'].append({'empty': empty, 'limit': limit, 'decision': decision})
    files = [HERE / name for name in ('PROTOCOL.md', 'engine.py', 'inputs.py', 'check.py', 'run.py')]
    files += [ROOT / name for name in ('data/corpus.json', 'experiments/clock_hall/check.py',
              'results/conditional_gap.json', 'results/token_dictionary_preflight.json')]
    result['hashes'] = {p.relative_to(ROOT).as_posix(): c.sha(p) for p in files}
    result['status'] = 'PASS_EXACT_BICLIQUE_ORACLE_SMALL_CLOCK_AND_BUDGET_PREFLIGHT'
    path.write_text(json.dumps(result, indent=2) + '\n')
    print('PASS N67 preflight', c.sha(path), flush=True)


def main():
    path = ROOT / 'results/bipartite_clock.json'
    pre_path = ROOT / 'results/bipartite_clock_preflight.json'
    assert not path.exists()
    pre = json.loads(pre_path.read_text())
    assert pre['status'] == 'PASS_EXACT_BICLIQUE_ORACLE_SMALL_CLOCK_AND_BUDGET_PREFLIGHT'
    for name, h in pre['hashes'].items():
        assert c.sha(ROOT / name) == h
    corpus = integrity()
    r = {'schema': 'eyes-pinned-bipartite-clock-v1', 'status': 'RUNNING_FULL_POSITIVE_GATES',
         'hashes': pre['hashes'] | {'results/bipartite_clock_preflight.json': c.sha(pre_path)},
         'analysis_cells_loaded': 1036, 'prefix_cells': 688, 'suffix_cells_unused': 348,
         'language_fits': 0, 'full_key_fits': 0, 'native_solver_calls': 0,
         'positives': [], 'conjugations': [], 'tests': []}
    directory = ROOT / 'results/bipartite_clock'
    directory.mkdir(exist_ok=True)
    def save():
        path.write_text(json.dumps(r, indent=2) + '\n')
    def artifact(name, payload):
        location = directory / (name + '.json.gz')
        assert not location.exists()
        location.write_bytes(gzip.compress(json.dumps(payload, separators=(',', ':')).encode(), mtime=0))
        return {'artifact': location.relative_to(ROOT).as_posix(), 'sha256': c.sha(location)}
    save()
    for i in range(32):
        fixture = inp.positive(i)
        assert fixture == c.positive(i)
        given = c.verify_fixture(fixture)
        start = time.monotonic()
        assessment = e.assess(c.prefix(fixture['raw']))
        d = c.validate(c.prefix(fixture['raw']), assessment, 83, 30)
        assert d['status'] != 'UNSAT_PINNED_HOLE', 'Valid positive excluded'
        entry = artifact(f'positive_{i}', {'fixture': fixture, 'given_hole': given, 'assessment': assessment})
        entry.update({'index': i, 'status': d['status'], 'nodes': d['counters']['nodes'],
                      'producer_and_literal_check_seconds': time.monotonic() - start})
        r['positives'].append(entry)
        save()
        print('Biclique positive', i, d['status'], d['counters']['nodes'], flush=True)
    base = inp.positive(0)
    for i in range(16):
        p = random.Random(inp.seed('rename', i)).sample(range(83), 83)
        q = [0] * 83
        for x in range(83):
            q[p[x]] = base['q'][x]
        raw = {name: [p[x] for x in row] for name, row in base['raw'].items()}
        given = c.verify_fixture(base | {'raw': raw, 'q': q})
        r['conjugations'].append({'index': i, 'permutation': p, 'hole': given, 'raw_sha256': e.digest(raw)})
    passed = all(x['status'] == 'SAT_NECESSARY_HOLE' for x in r['positives'])
    r['positive_gate'] = 'PASS_NECESSARY_HOLE_DECISION' if passed else 'FAILED_POSITIVE_DECISION_GATE'
    save()
    if passed:
        raw_controls = c.controls(corpus)
        r['status'] = 'RUNNING_TARGET_AND_MATCHED_CONTROLS'
        save()
        for kind, index, raw in [('target', 0, corpus)] + [('control', i, row) for i, row in enumerate(raw_controls)]:
            start = time.monotonic()
            assessment = e.assess(c.prefix(raw))
            d = c.validate(c.prefix(raw), assessment, 83, 30)
            entry = artifact(f'{kind}_{index}', assessment)
            entry.update({'kind': kind, 'index': index, 'raw_sha256': e.digest(raw),
                          'status': d['status'], 'nodes': d['counters']['nodes'],
                          'producer_and_literal_check_seconds': time.monotonic() - start})
            r['tests'].append(entry)
            save()
            print('Biclique', kind, index, d['status'], d['counters']['nodes'], flush=True)
    r['status'] = 'FINISHED_PINNED_HOLE_DECISIONS_AUDIT_PENDING'
    save()
    print('N67 result', c.sha(path), flush=True)


if __name__ == '__main__':
    preflight() if '--preflight' in sys.argv else main()
