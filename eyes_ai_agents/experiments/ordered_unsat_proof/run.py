"""Independent direct CNF encoding, proof-producing child, external checker."""
import hashlib
import itertools
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT/'experiments/ordered_joint_chart'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(part):
    p = []
    for n in part:
        block = list(range(len(p),len(p)+n))
        p += block[1:]+block[:1]
    return p


def encode(maps,labels,n):
    counter,clauses = 0,[]
    def fresh(size):
        nonlocal counter
        result = list(range(counter+1,counter+size+1))
        counter += size
        return result
    def onehot(block):
        clauses.append(block[:])
        clauses.extend([-a,-b] for a,b in itertools.combinations(block,2))
    left,right = {},{}
    for x in labels:
        left[x],right[x] = fresh(n),fresh(n)
        onehot(left[x]); onehot(right[x])
        clauses.extend([-left[x][v],-right[x][v]] for v in range(n))
    for x,y in itertools.combinations(labels,2):
        clauses.extend([-left[x][a],-right[x][b],-left[y][a],-right[y][b]]
                       for a in range(n) for b in range(n) if a != b)
    actions = []
    for j in range(len(maps)-1):
        matrix = [fresh(n) for _ in range(n)]
        for row in matrix:
            onehot(row)
        for col in zip(*matrix):
            onehot(list(col))
        actions.append(matrix)
    parts = [(1,1,1),(1,2),(3,)] if n == 3 else [(1,1,1,1,1,1,3),(1,1,1,1,1,4),(1,1,1,1,2,3),(1,1,1,1,5)]
    stutters = [canonical(p) for p in parts]
    kinds = fresh(len(parts)); onehot(kinds)
    for j,m in enumerate(maps):
        for x,y in m.items():
            for coords in (left,right):
                if j < len(actions):
                    for a in range(n):
                        for b in range(n):
                            clauses.append([-coords[x][a],-actions[j][a][b],coords[y][b]])
                else:
                    for k,p in enumerate(stutters):
                        for a in range(n):
                            clauses.append([-kinds[k],-coords[x][a],coords[y][p[a]]])
    fixed = sorted(x for x,y in maps[-1].items() if x == y)
    if fixed:
        x = fixed[0]
        clauses.extend([-left[x][a],-right[x][b]] for a in range(n) for b in range(n) if a >= b)
    meta = {'n':n,'labels':labels,'maps':maps,'left':left,'right':right,'actions':actions,
            'kinds':kinds,'stutters':stutters,'variables':counter,'clauses':len(clauses)}
    return meta,clauses


def worker(name):
    from ortools.sat.python import cp_model
    start = time.monotonic()
    lines = (HERE/f'{name}.cnf').read_text().splitlines()
    variables = int(lines[0].split()[2])
    model = cp_model.CpModel()
    literals = [model.new_bool_var(f'v{k+1}') for k in range(variables)]
    for line in lines[1:]:
        clause = list(map(int,line.split()))[:-1]
        model.add_bool_or([literals[abs(v)-1] if v > 0 else literals[-v-1].Not() for v in clause])
    proofdir = HERE/f'{name}.proof'
    proofdir.mkdir(exist_ok=True)
    os.chdir(proofdir)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.cp_model_presolve = False
    solver.parameters.linearization_level = 0
    solver.parameters.symmetry_level = 0
    solver.parameters.output_drat_proof = True
    solver.parameters.max_time_in_seconds = max(.001,175-(time.monotonic()-start))
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    logs = []
    solver.log_callback = logs.append
    status = solver.solve(model)
    text = ''.join(logs)
    (HERE/f'{name}.native.log').write_text(text)
    phase = re.search(r'Starting search at ([0-9.]+)s',text)
    answer = 'SAT' if status in (cp_model.OPTIMAL,cp_model.FEASIBLE) else 'UNSAT' if status == cp_model.INFEASIBLE else 'UNKNOWN'
    result = {'status':answer,'seconds':time.monotonic()-start,
              'stats':{'branches':solver.num_branches,'conflicts':solver.num_conflicts},
              'search_start_seconds':float(phase[1]) if phase else None,
              'backend':'CP-SAT pure Boolean DRAT','threads':1,
              'native_log_sha256':digest(HERE/f'{name}.native.log')}
    if answer == 'SAT':
        result['model'] = [k+1 if solver.value(v) else -k-1 for k,v in enumerate(literals)]
    elif answer == 'UNSAT':
        (HERE/f'{name}.drat').write_bytes((proofdir/'drat.txt').read_bytes())
        result['proof_sha256'] = digest(HERE/f'{name}.drat')
        result['proof_lines'] = len((HERE/f'{name}.drat').read_bytes().splitlines())
    (HERE/f'{name}.native.json').write_text(json.dumps(result,indent=2)+'\n')


def check_proof(name,cnf=None,proof=None):
    args = [str(HERE/'drat-trim.exe'),str(cnf or HERE/f'{name}.cnf'),str(proof or HERE/f'{name}.drat')]
    start = time.monotonic()
    try:
        proc = subprocess.run(args,capture_output=True,text=True,timeout=60)
        text = proc.stdout+proc.stderr
        verified = any(line.strip() == 's VERIFIED' for line in text.splitlines())
        out = {'verified':verified,'exit_code':proc.returncode,'seconds':time.monotonic()-start}
    except subprocess.TimeoutExpired:
        text = 'CHECKER TIMEOUT\n'
        out = {'verified':False,'timeout':True,'seconds':time.monotonic()-start}
    (HERE/f'{name}.check.log').write_text(text)
    out['log_sha256'] = digest(HERE/f'{name}.check.log')
    return out


def run_case(name,maps,labels,n,expected):
    meta,clauses = encode(maps,labels,n)
    (HERE/f'{name}.meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (HERE/f'{name}.cnf').open('w') as out:
        out.write(f'p cnf {meta["variables"]} {len(clauses)}\n')
        for clause in clauses:
            out.write(' '.join(map(str,clause))+' 0\n')
    start = time.monotonic()
    with subprocess.Popen([sys.executable,'-B',str(Path(__file__)),'--worker',name],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) as process:
        try:
            stdout,stderr = process.communicate(timeout=180)
            if process.returncode:
                raise RuntimeError(stdout+stderr)
            native = json.loads((HERE/f'{name}.native.json').read_text())
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate()
            native = {'status':'UNKNOWN_TIMEOUT'}
    native.update(cnf_sha256=digest(HERE/f'{name}.cnf'),meta_sha256=digest(HERE/f'{name}.meta.json'),
                  total_seconds=time.monotonic()-start,expected=expected)
    if native['status'] == 'UNSAT':
        native['checker'] = check_proof(name)
    if native['status'] == 'SAT':
        true = {v for v in native['model'] if v > 0}
        assert all(any(lit in true if lit > 0 else -lit not in true for lit in clause) for clause in clauses)
        pick = lambda block: next(i for i,v in enumerate(block) if v in true)
        native['chart'] = {x:[pick(meta['left'][x]),pick(meta['right'][x])] for x in labels}
        native['permutations'] = [[pick(row) for row in matrix] for matrix in meta['actions']]
        native['permutations'].append(meta['stutters'][pick(meta['kinds'])])
    print(name,native['status'],round(native['total_seconds'],3),native.get('checker',{}),flush=True)
    return native


def main():
    start = time.monotonic()
    old = json.loads((OLD/'result.json').read_text())
    integer = lambda maps:[{int(k):v for k,v in m.items()} for m in maps]
    cases = []
    admitted = True
    for j,case in enumerate(old['tiny']):
        expected = 'SAT' if case['compatible_charts'] else 'UNSAT'
        fit = run_case(f'tiny_{j}',integer(case['maps']),list(range(6)),3,expected)
        cases.append(fit)
        admitted &= fit['status'] == expected and (expected != 'UNSAT' or fit['checker']['verified'])
        if not admitted:
            break
    (HERE/'invalid.cnf').write_text('p cnf 1 1\n1 0\n')
    (HERE/'invalid.drat').write_text('0\n')
    invalid = check_proof('invalid')
    assert not invalid['verified']
    sources = json.loads((OLD/'sources.json').read_text())
    controls = []
    if admitted:
        for j,s in enumerate(sources):
            fit = run_case(f'source_{j}',integer(s['maps']),list(range(68)),9,'SAT')
            controls.append(fit)
            admitted &= fit['status'] == 'SAT'
            if not admitted:
                break
    target = run_case('actual',integer(old['actual_maps']),old['actual_labels'],9,'UNSAT') if admitted else None
    inputs = [ROOT/'data/corpus.json',OLD/'result.json',OLD/'sources.json',HERE/'PLAN.md',HERE/'run.py',HERE/'drat-trim.c',HERE/'drat-trim.exe']
    result = {'tiny':cases,'invalid_proof':invalid,'controls':controls,'target_admitted':admitted,
              'actual':target,'seconds':time.monotonic()-start,
              'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):digest(p) for p in inputs}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--worker':
        worker(sys.argv[2])
    else:
        main()
