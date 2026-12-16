import hashlib
import itertools
import json
import random
import sys
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent/'signed_wheel'
CORPUS = HERE.parents[1]/'data/corpus.json'
sys.path.insert(0,str(PREVIOUS))
from run import allowed, plant, walk_replay


def sha(data):
    return hashlib.sha256(data).hexdigest()


def decode(rows,chart,signs,n,k,s):
    result = []
    for row in rows:
        p = 0
        out = []
        for c in row:
            head = (chart[c]+p)%n
            if head>=k:
                break
            out.append(head)
            p = (p+s*(2*signs[head]-1))%n
        result.append(out)
    return result


def solve(rows,n,k,s,seconds,workers,log=None):
    model = cp_model.CpModel()
    root = [model.new_int_var(0,n-1,f'q{i}') for i in range(n)]
    model.add_all_different(root)
    signs = [model.new_bool_var(f'u{h}') for h in range(k)]
    phases = {():0}
    bits = {}
    for row in rows:
        for t,c in enumerate(row):
            parent,child = tuple(row[:t]),tuple(row[:t+1])
            if child in bits:
                continue
            name = len(bits)
            d = model.new_bool_var(f'd{name}')
            h = model.new_int_var(0,k-1,f'h{name}')
            model.add_element(h,signs,d)
            readwrap = model.new_bool_var(f'carry{name}')
            model.add(h==root[c]+phases[parent]-n*readwrap)
            domain = sorted({(s*(2*j-t-1))%n for j in range(t+2)})
            p = model.new_int_var_from_domain(cp_model.Domain.from_values(domain),f'p{name}')
            under = model.new_bool_var(f'under{name}')
            over = model.new_bool_var(f'over{name}')
            model.add_implication(under,~d)
            model.add_implication(over,d)
            model.add(p==phases[parent]+s*(2*d-1)+n*(under-over))
            phases[child] = p
            bits[child] = d
    model.add(bits[(rows[0][0],)]==1)
    cuts = set()
    for row in rows:
        for t,c in enumerate(row):
            for next_t in range(t+1,min(len(row),t+6)):
                end = tuple(row[:next_t])
                if row[next_t]!=c or (end,t) in cuts:
                    continue
                cuts.add((end,t))
                domain = allowed(n,k,s,next_t-t)
                if not domain:
                    model.add_bool_or([])
                else:
                    model.add_linear_expression_in_domain(
                        sum(bits[tuple(row[:i+1])] for i in range(t,next_t)),
                        cp_model.Domain.from_values(domain))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.num_search_workers = workers
    solver.parameters.random_seed = 1196
    if log:
        out = []
        solver.parameters.log_search_progress = True
        solver.parameters.log_to_stdout = False
        solver.log_callback = out.append
    status = solver.solve(model)
    report = dict(status=solver.status_name(status),seconds=solver.wall_time,
                  conflicts=solver.num_conflicts,branches=solver.num_branches,
                  edges=len(bits),short_return_cuts=len(cuts))
    if log:
        log.write_text('\n'.join(out),encoding='utf-8')
        report['log_sha256'] = sha(log.read_bytes())
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        q,u = [solver.value(v) for v in root],[solver.value(v) for v in signs]
        assert walk_replay(rows,q,u,n,k,s)
        assert u[q[rows[0][0]]]==1
        report.update(chart=q,selector=u)
    return report


def tiny():
    n,k,s=5,2,2
    rng = random.Random(16196)
    keys = list(itertools.product(itertools.permutations(range(n)),itertools.product((0,1),repeat=k)))
    yes = 0
    for j in range(36):
        root,u = rng.choice(keys)
        rows = []
        for _ in range(2):
            p = 0
            vals = []
            for h in rng.choices(range(k),k=6):
                vals.append(root.index((h-p)%n))
                p = (p+s*(2*u[h]-1))%n
            rows.append(vals)
        if j%2:
            values = rng.sample(range(n),n)
            rows[1] = [values[x] for x in rows[1]]
        feasible = any(walk_replay(rows,q,b,n,k,s) for q,b in keys)
        out = solve(rows,n,k,s,1,1)
        assert out['status']==('OPTIMAL' if feasible else 'INFEASIBLE'),out
        yes+=feasible
    assert 0<yes<36
    return dict(cases=36,keys=len(keys),feasible=yes)


def main():
    data = CORPUS.read_bytes()
    old = (PREVIOUS/'result.json').read_bytes()
    source = json.loads(old)
    ct = json.loads(data)
    full = [ct['full'][n] for n in ct['names']]
    assert sum(map(len,full))==1036 and source['corpus_sha256']==sha(data)
    cases = {(r['k'],r['s'],r['raw']):r for r in source['cases'] if r['stage']=='plant'}
    output = dict(corpus_sha256=sha(data),source_sha256=sha(old),code_sha256=sha(Path(__file__).read_bytes()),
                  tiny=tiny(),cases=[])
    for k,s,raw in [(27,30,0),(37,37,1)]:
        rows = [r[raw:] for r in full]
        controls,truth = plant(rows,83,k,s,cases[k,s,raw]['seed'])
        assert truth==cases[k,s,raw]['known']
        true = decode(controls,truth['chart'],truth['selector'],83,k,s)
        for depth,budget in [(24,15),(42,30),(None,60)]:
            for kind,sample in [('plant',controls),('eyes',rows)]:
                prefix = [r[:depth] for r in sample]
                label = f'{kind}_{k}_{s}_{raw}_{depth or "full"}'
                r = solve(prefix,83,k,s,budget,16,HERE/(label+'.log'))
                r.update(label=label,kind=kind,depth=depth,budget=budget,k=k,s=s,raw=raw,
                         prefix_sha256=sha(json.dumps(prefix).encode()))
                if 'chart' in r:
                    all_reads = decode(sample,r['chart'],r['selector'],83,k,s)
                    r['first_unreadable_raw'] = [raw+len(v) if len(v)<len(row) else None
                                                for v,row in zip(all_reads,sample)]
                    assert all(len(v)>=len(p) for v,p in zip(all_reads,prefix))
                    if kind=='plant':
                        r['agree_on_readable_reserve'] = max(
                            sum(a==b for i,j,p in zip(all_reads,true,prefix) for a,b in zip(i[len(p):],j[len(p):])),
                            sum(a==k-1-b for i,j,p in zip(all_reads,true,prefix) for a,b in zip(i[len(p):],j[len(p):])))
                output['cases'].append(r)
                final = HERE/'residue.json'
                staged = final.with_suffix('.tmp')
                staged.write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
                staged.replace(final)
                print(label,r['status'],r['seconds'],r.get('first_unreadable_raw'),flush=True)
                if 'chart' not in r:
                    break
            if 'chart' not in r:
                break


if __name__=='__main__':
    main()
