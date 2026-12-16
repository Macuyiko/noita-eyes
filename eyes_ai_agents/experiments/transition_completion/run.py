"""N71 exact finite proof/capability orchestration; no plaintext fitting."""
import gzip
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from experiments.transition_completion import engine as e, inputs as inp, check as c


def bindings():
    paths = [HERE / name for name in ('PROTOCOL.md', 'engine.py', 'inputs.py', 'check.py', 'run.py')]
    paths += [ROOT / name for name in ('data/corpus.json', 'results/conditional_gap.json', 'results/joint_reserve_language.json')]
    return {path.relative_to(ROOT).as_posix(): inp.sha(path) for path in paths}


def preflight():
    path = ROOT / 'results/transition_completion_preflight.json'
    artifact = ROOT / 'results/transition_completion_tiny.json.gz'
    assert not path.exists() and not artifact.exists()
    inp.corpus()  # integrity and full shape only, no target transition statistics
    records = []
    for n in (3, 4):
        cells, _ = c.oracle_graphs(n)
        for mask in range(1 << len(cells)):
            edges = [list(edge) for bit, edge in enumerate(cells) if mask & (1 << bit)]
            for cap in range(1, n):
                result = e.decide(edges, n, cap)
                c.validate(edges, n, cap, result)
                records.append({'n': n, 'mask': mask, 'cap': cap, 'result': result})
    statuses = c.check_tiny(records)
    artifact.write_bytes(gzip.compress(json.dumps(records, separators=(',', ':')).encode(), mtime=0))
    report = {'status': 'PASS_COMPLETE_SMALL_GRAPH_ORACLES_AND_CERTIFICATE_MUTATIONS', 'hashes': bindings(),
              'tiny_artifact': artifact.relative_to(ROOT).as_posix(), 'tiny_artifact_sha256': inp.sha(artifact),
              'tiny_status_counts': statuses, 'tiny_cases': len(records), 'negative_fixtures': c.negatives(), 'python': sys.version}
    path.write_text(json.dumps(report, indent=2) + '\n')
    print('PASS N71 preflight', inp.sha(path), statuses, flush=True)


def analyze(raw, given_key=None):
    cut = inp.prefix(raw)
    source_edges = e.edges_from_raw(cut, 0)
    assert source_edges == c.sources(cut, 0)
    edges = [source['edge'] for source in source_edges]
    payload = {'n': 83, 'reset': 0, 'caps': [26, 27, 30], 'raw_sha256': inp.digest(cut), 'full_raw_sha256': inp.digest(raw),
               'cells': sum(map(len, cut.values())), 'source_edges': source_edges, 'given_key': given_key,
               'supplied_key_sha256': given_key['key_sha256'] if given_key else None,
               'observed_outdegree_max': max(sum(u == i for u, _ in edges) for i in range(83)),
               'observed_indegree_max': max(sum(v == i for _, v in edges) for i in range(83)),
               'results': [e.decide(edges, 83, cap) for cap in (26, 27, 30)]}
    c.validate_case(cut, payload, [26, 27, 30], 83, 0)
    return payload


def main():
    path = ROOT / 'results/transition_completion.json'
    assert not path.exists()
    pre_path = ROOT / 'results/transition_completion_preflight.json'
    pre = json.loads(pre_path.read_text())
    assert pre['status'] == 'PASS_COMPLETE_SMALL_GRAPH_ORACLES_AND_CERTIFICATE_MUTATIONS' and pre['hashes'] == bindings()
    assert inp.sha(ROOT / pre['tiny_artifact']) == pre['tiny_artifact_sha256']
    corpus = inp.corpus()
    directory = ROOT / 'results/transition_completion'
    directory.mkdir(exist_ok=True)
    result = {'status': 'RUNNING_NECESSARY_COMPLETION', 'scope': c.SCOPE.copy(), 'analysis_cells_loaded': 1036,
              'actual_key_or_language_fits': 0, 'hashes': bindings() | {pre_path.relative_to(ROOT).as_posix(): inp.sha(pre_path),
                                                                    pre['tiny_artifact']: pre['tiny_artifact_sha256']},
              'cases': [], 'renamings': [], 'full_systems': 0, 'python': sys.version}
    def save():
        path.write_text(json.dumps(result, indent=2) + '\n')
    save()
    positives = []
    for i in range(32):
        plant = inp.positive(i)
        assert plant == c.positive(i)
        c.check_positive(plant)
        positives.append(plant)
    controls = inp.controls(corpus)
    assert controls == c.controls(corpus)
    cases = [(f'positive{i}', plant['raw'], plant) for i, plant in enumerate(positives)]
    cases += [('actual', corpus, None)] + [(f'control{i}', raw, None) for i, raw in enumerate(controls)]
    for name, raw, given_key in cases:
        start = time.monotonic()
        payload = analyze(raw, given_key)
        statuses = [r['status'] for r in payload['results']]
        if given_key:
            assert all(status == 'SAT_NONCOMMUTING_RELAXATION_NOT_ADDITIVE_KEY' for status in statuses)
        location = directory / f'{name}.json.gz'
        assert not location.exists()
        location.write_bytes(gzip.compress(json.dumps(payload, separators=(',', ':')).encode(), mtime=0))
        result['cases'].append({'name': name, 'artifact': location.relative_to(ROOT).as_posix(), 'sha256': inp.sha(location),
                                'statuses': statuses, 'producer_plus_certificate_checks_seconds': time.monotonic() - start})
        result['full_systems'] += 3
        save()
        print('N71', name, 'out', payload['observed_outdegree_max'], 'in', payload['observed_indegree_max'], statuses, flush=True)
    first = positives[0]
    first_edges = e.edges_from_raw(inp.prefix(first['raw']))
    for i in range(16):
        permutation = [0] + random.Random(inp.seed('rename', i)).sample(range(1, 83), 82)
        raw = {name: [permutation[c0] for c0 in row] for name, row in first['raw'].items()}
        q = [0] * 83
        for c0 in range(83):
            q[permutation[c0]] = first['q'][c0]
        c.check_positive(first | {'raw': raw, 'q': q})
        transformed = {tuple([permutation[source['edge'][0]], permutation[source['edge'][1]]]) for source in first_edges}
        assert transformed == {tuple(source['edge']) for source in e.edges_from_raw(inp.prefix(raw))}
        result['renamings'].append({'index': i, 'permutation': permutation, 'raw_sha256': inp.digest(raw), 'q_sha256': inp.digest(q)})
    assert result['full_systems'] == 147
    result['status_counts'] = dict(Counter(status for entry in result['cases'] for status in entry['statuses']))
    result['status'] = 'FINISHED_NECESSARY_COMPLETION_AUDIT_PENDING'
    save()
    print('N71 result', inp.sha(path), result['status_counts'], flush=True)


if __name__ == '__main__':
    preflight() if '--preflight' in sys.argv else main()
