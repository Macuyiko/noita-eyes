"""N50 disposable native worker. Parent owns deadlines and final admission."""
import hashlib
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    marker = Path(sys.argv[1])
    assert not marker.exists(), 'Preserve original worker journal'
    payload = sys.stdin.buffer.read()
    job = json.loads(payload)
    job_hash = hashlib.sha256(payload).hexdigest()

    def event(phase, **extra):
        with marker.open('a', encoding='utf-8') as stream:
            stream.write(json.dumps({'phase': phase, 'monotonic_ns': time.perf_counter_ns(), 'job_sha256': job_hash, **extra}) + '\n')
            stream.flush()

    event('BOOT', kind=job['kind'])
    if job['kind'] == 'spin':
        event('CPU_SPIN')
        while True:
            pass

    import pysat
    import pysolvers
    from pysat.solvers import Minisat22
    assert pysat.__version__ == '1.9.dev17'
    dependency = {'solver': 'Minisat22', 'python_sat_version': pysat.__version__,
                  'pysat_path': pysat.__file__, 'pysat_sha256': file_hash(pysat.__file__),
                  'native_path': pysolvers.__file__, 'native_sha256': file_hash(pysolvers.__file__),
                  'python': sys.version, 'executable': sys.executable, 'executable_sha256': file_hash(sys.executable)}
    if job['kind'] == 'boolean_batch':
        answers = []
        for i, cnf in enumerate(job['cnfs']):
            with Minisat22(bootstrap_with=cnf, with_proof=False) as solver:
                event('SOLVE_ENTER', index=i)
                result = solver.solve()
                stats = solver.accum_stats()
                event('SOLVE_EXIT', index=i, sat=result, statistics=stats)
                answers.append({'sat': result, 'model': solver.get_model() if result else None, 'statistics': stats})
        output = {'status': 'FINISHED_BATCH', 'answers': answers, 'dependencies': dependency,
                  'job_sha256': job_hash, 'native_calls': len(answers)}
    elif job['kind'] == 'php':
        pigeons, holes = 20, 19
        cnf = []
        for p in range(pigeons):
            row = [1 + p * holes + h for h in range(holes)]
            cnf.append(row)
            cnf.extend([-row[a], -row[b]] for a in range(holes) for b in range(a + 1, holes))
        for h in range(holes):
            cnf.extend([-(1 + a * holes + h), -(1 + b * holes + h)] for a in range(pigeons) for b in range(a + 1, pigeons))
        with Minisat22(bootstrap_with=cnf, with_proof=False) as solver:
            event('CNF_BUILT', clauses=len(cnf), dependencies=dependency)
            event('SOLVE_ENTER')
            result = solver.solve()
            stats = solver.accum_stats()
            event('SOLVE_EXIT', sat=result, statistics=stats)
            output = {'status': 'SAT' if result else 'UNSAT_UNVERIFIED', 'model': solver.get_model() if result else None,
                      'statistics': stats, 'dependencies': dependency, 'native_calls': 1, 'job_sha256': job_hash}
    elif job['kind'] == 'joint':
        import encoding
        ctx = encoding.build(job['raw'], job['n'], job['cap'])
        with Minisat22(with_proof=False) as solver:
            event('CNF_LOADING', variables=ctx['variables'], clauses=ctx['clauses'], dependencies=dependency)
            summary = encoding.stream(ctx, consumer=solver.add_clause)
            event('CNF_BUILT', cnf=summary)
            event('SOLVE_ENTER')
            result = solver.solve()
            stats = solver.accum_stats()
            event('SOLVE_EXIT', sat=result, statistics=stats)
            output = {'status': 'SAT' if result else 'UNSAT_UNVERIFIED', 'model': solver.get_model() if result else None,
                      'statistics': stats, 'cnf': summary, 'dependencies': dependency, 'native_calls': 1, 'job_sha256': job_hash}
    else:
        raise ValueError('Unknown frozen job kind')
    event('COMPLETED', status=output['status'])
    print(json.dumps(output), flush=True)


if __name__ == '__main__':
    main()
