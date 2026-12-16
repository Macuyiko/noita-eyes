from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

from project import boundary_prefix
from run import target_inputs, worker

HERE = Path(__file__).resolve().parent


def candidates(case):
    assert case['counts']['CAP'] == case['counts']['UNRUN'] == 0
    return [tuple(entry['history']) for entry in case['histories'] if entry['status'] == 'FIT']


def main():
    current = (HERE / 'result.json').read_bytes()
    previous = (HERE.parent / 'r1_separator_rotations' / 'result.json').read_bytes()
    projection, prior = json.loads(current), json.loads(previous)
    corpus, inputs = target_inputs()
    assert corpus == projection['corpus_sha256'] == prior['corpus_sha256']
    directory = {label: rows for label, rows, _, _ in inputs}
    earlier = {(p['label'], tuple(p['steps'])): p for p in prior['targets']}
    jobs = []
    for case in projection['cases']:
        key = case['label'], tuple(case['steps'])
        if earlier[key]['status'] == 'UNKNOWN':
            jobs.append((key[0], directory[key[0]], key[1], candidates(case)))
    assert len(jobs) == 25

    checks = [(f"plant_{p['fixture']['seed']}", p['fixture']['rows'],
               p['fixture']['steps'], candidates(p['projection'])) for p in projection['controls']]
    result = dict(corpus_sha256=corpus, source_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                  projection_sha256=sha256(current).hexdigest(),
                  prior_sha256=sha256(previous).hexdigest(), controls=[], targets=[])

    def save():
        (HERE / 'full_recheck.json').write_text(json.dumps(result, indent=2)+'\n',
                                               encoding='utf-8')

    with ProcessPoolExecutor(max_workers=4) as pool:
        for entry in pool.map(worker, checks):
            assert entry['status'] == 'FIT'
            result['controls'].append(entry)
            print(entry['label'], entry['status'], entry['nodes'], flush=True)
        save()
        for job, entry in zip(jobs, pool.map(worker, jobs)):
            entry['history_count'] = len(job[3])
            if entry['status'] == 'FIT':
                paths = [boundary_prefix(row, entry['deck'], job[2], 2) for row in job[1]]
                assert all(path is not None for path in paths)
            result['targets'].append(entry)
            print(entry['label'], entry['steps'], entry['status'], entry['nodes'],
                  entry['farthest'], flush=True)
            save()


if __name__ == '__main__':
    main()
