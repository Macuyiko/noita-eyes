"""N50 parent deadline policy. No native conflict cap and no continuation."""
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def reference(path):
    return {'path': str(path.relative_to(ROOT)).replace('\\', '/'), 'sha256': sha(path)}


def run(job, name, seconds):
    assert re.fullmatch(r'[a-z0-9_]+', name) and seconds >= 0
    directory = ROOT / 'results/reserve_permutation_search/jobs'
    directory.mkdir(parents=True, exist_ok=True)
    paths = {kind: directory / f'{name}.{suffix}' for kind, suffix in
             (('input', 'input.json'), ('stdout', 'stdout.txt'), ('stderr', 'stderr.txt'), ('marker', 'events.jsonl'), ('result', 'result.json'))}
    assert all(not p.exists() for p in paths.values()), 'Preserve original worker artifacts; no retries'
    payload = json.dumps(job, separators=(',', ':')).encode()
    paths['input'].write_bytes(payload)
    record = {'name': name, 'deadline_seconds': seconds, 'policy': 'Popen.communicate(timeout)->kill->communicate/reap',
              'launched': False, 'pid': None, 'deadline_event': False, 'kill_requested': False, 'reaped': False,
              'returncode': None, 'elapsed_seconds': 0., 'overshoot_seconds': 0., 'kill_reap_seconds': None,
              'native_statistics': None, 'worker': None, 'status': 'UNKNOWN_NO_RUN', 'input': reference(paths['input']),
              'worker_source_sha256': sha(HERE / 'worker.py'), 'parent_source_sha256': sha(Path(__file__))}
    stdout, stderr = b'', b''
    if seconds > 0:
        started = time.perf_counter()
        record['start_monotonic_ns'] = time.perf_counter_ns()
        try:
            child = subprocess.Popen([sys.executable, '-B', str(HERE / 'worker.py'), str(paths['marker'])],
                                     cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            record['launched'], record['pid'] = True, child.pid
            try:
                stdout, stderr = child.communicate(input=payload, timeout=seconds)
            except subprocess.TimeoutExpired:
                record['deadline_event'], record['kill_requested'] = True, True
                killed = time.perf_counter()
                record['kill_monotonic_ns'] = time.perf_counter_ns()
                child.kill()
                stdout, stderr = child.communicate()
                record['kill_reap_seconds'] = time.perf_counter() - killed
            record['reaped'], record['returncode'] = True, child.returncode
            record['end_monotonic_ns'] = time.perf_counter_ns()
            record['elapsed_seconds'] = time.perf_counter() - started
            record['overshoot_seconds'] = max(0., record['elapsed_seconds'] - seconds)
            if record['deadline_event']:
                record['status'] = 'UNKNOWN_TIMEOUT'
            elif child.returncode != 0:
                record['status'] = 'INVALID_RUNTIME'
            else:
                try:
                    response = json.loads(stdout)
                    record['worker'] = response
                    record['status'] = response['status']
                    record['native_statistics'] = response.get('statistics')
                except (ValueError, KeyError):
                    record['status'] = 'INVALID_RUNTIME'
        except OSError as exc:
            record['status'], record['launch_error'] = 'INVALID_RUNTIME', repr(exc)
            record['elapsed_seconds'] = time.perf_counter() - started
    paths['stdout'].write_bytes(stdout)
    paths['stderr'].write_bytes(stderr)
    record['stdout'], record['stderr'] = reference(paths['stdout']), reference(paths['stderr'])
    record['marker'] = reference(paths['marker']) if paths['marker'].exists() else None
    paths['result'].write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    return {**record, 'result_reference': reference(paths['result'])}
