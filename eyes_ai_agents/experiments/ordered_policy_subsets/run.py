import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT/'experiments/ordered_unsat_proof'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_text())


def clauses(p):
    lines = p.read_text().splitlines()
    header = lines[0].split()
    out = [list(map(int,line.split()))[:-1] for line in lines[1:]]
    assert len(out) == int(header[3])
    return int(header[2]),out


def ownership(meta,clause):
    if len(clause) != 3:
        return None
    owners = [{v for row in matrix for v in row} for matrix in meta['actions']]+[set(meta['kinds'])]
    found = [j for j,group in enumerate(owners) if any(abs(lit) in group for lit in clause)]
    assert len(found) == 1
    return found[0]


def worker(name):
    import pycryptosat
    start = time.monotonic()
    variables,cnf = clauses(HERE/f'{name}.cnf')
    solver = pycryptosat.Solver(threads=16,time_limit=90)
    solver.add_clauses(cnf)
    native_start = time.monotonic()
    answer,model = solver.solve(time_limit=90)
    out = {'status':'SAT' if answer is True else 'UNSAT' if answer is False else 'UNKNOWN',
           'seconds':time.monotonic()-start,'native_seconds':time.monotonic()-native_start,
           'threads':16,'budget':90,'backend':f'CryptoMiniSat{pycryptosat.__version__}',
           'options':'defaults','hints':False,'variables':variables,'clauses':len(cnf)}
    if answer is True:
        assert all(any(model[abs(lit)] == (lit > 0) for lit in c) for c in cnf)
        out['model'] = [k if model[k] else -k for k in range(1,variables+1)]
    (HERE/f'{name}.native.json').write_text(json.dumps(out,indent=2)+'\n')


def case(name,original,drop=None):
    variables,cnf = clauses(OLD/f'{original}.cnf')
    meta = read(OLD/f'{original}.meta.json')
    removed = []
    if drop is not None:
        retained = []
        for k,c in enumerate(cnf):
            if ownership(meta,c) == drop:
                removed.append(k)
            else:
                retained.append(c)
        cnf = retained
    if drop is None:
        (HERE/f'{name}.cnf').write_bytes((OLD/f'{original}.cnf').read_bytes())
    else:
        with (HERE/f'{name}.cnf').open('w') as f:
            f.write(f'p cnf {variables} {len(cnf)}\n')
            for c in cnf:
                f.write(' '.join(map(str,c))+' 0\n')
    start = time.monotonic()
    with subprocess.Popen([sys.executable,'-B',str(Path(__file__)),'--worker',name],
                          stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) as process:
        try:
            stdout,stderr = process.communicate(timeout=100)
            if process.returncode:
                raise RuntimeError(f'{name}: exit{process.returncode}: '+stdout+stderr)
            fit = read(HERE/f'{name}.native.json')
        except subprocess.TimeoutExpired:
            process.kill(); process.communicate()
            fit = {'status':'UNKNOWN_CHILD_TIMEOUT','threads':16,'budget':90}
    fit.update(name=name,original=original,drop=drop,removed_clause_indices=removed,
               cnf_sha256=sha(HERE/f'{name}.cnf'),original_cnf_sha256=sha(OLD/f'{original}.cnf'),
               metadata_sha256=sha(OLD/f'{original}.meta.json'),wall_seconds=time.monotonic()-start)
    if fit['status'] == 'SAT':
        truth = {x for x in fit['model'] if x > 0}
        choose = lambda block:next(k for k,x in enumerate(block) if x in truth)
        chart = {int(x):[choose(meta['left'][x]),choose(meta['right'][x])] for x in meta['left']}
        actions = [[choose(row) for row in matrix] for matrix in meta['actions']]
        actions.append(meta['stutters'][choose(meta['kinds'])])
        maps = [{int(k):v for k,v in m.items()} for m in meta['maps']]
        failures = []
        for j,(m,p) in enumerate(zip(maps,actions,strict=True)):
            bad = [[x,y] for x,y in m.items() if [p[a] for a in chart[x]] != chart[y]]
            if j != drop:
                assert not bad
            failures.append(bad)
        fit.update(chart=chart,permutations=actions,failed_edges_by_map=failures)
    print(name,fit['status'],round(fit['wall_seconds'],3),'removed',len(removed),flush=True)
    return fit


def main():
    start = time.monotonic()
    prior = read(OLD/'result.json')
    for name in [f'tiny_{j}' for j in range(8)]+['source_0','source_1','actual']:
        fit = prior['actual'] if name == 'actual' else prior['controls'][int(name[-1])] if name.startswith('source') else prior['tiny'][int(name[-1])]
        assert sha(OLD/f'{name}.cnf') == fit['cnf_sha256']
        assert sha(OLD/f'{name}.meta.json') == fit['meta_sha256']
    tiny,controls = [],[]
    gate = True
    for j in range(8):
        fit = case(f'tiny_{j}',f'tiny_{j}')
        tiny.append(fit)
        gate &= fit['status'] == ('SAT' if j < 4 else 'UNSAT')
        if not gate:
            break
    if gate:
        for j in range(2):
            fit = case(f'source_{j}',f'source_{j}')
            controls.append(fit)
            gate &= fit['status'] == 'SAT'
            if not gate:
                break
    actual = case('full','actual') if gate else None
    subsets = []
    if actual and actual['status'] == 'UNSAT':
        for j in range(4):
            subsets.append(case(f'drop_{j}','actual',drop=j))
    result = {'tiny':tiny,'controls':controls,'target_admitted':gate,'full':actual,'subsets':subsets,
              'seconds':time.monotonic()-start,
              'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p)
                        for p in (ROOT/'data/corpus.json',OLD/'result.json',HERE/'PLAN.md',HERE/'run.py')}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--worker':
        worker(sys.argv[2])
    else:
        main()
