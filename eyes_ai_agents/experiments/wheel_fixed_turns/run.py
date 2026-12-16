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
from run import plant


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def trace(rows,chart,selector,n,k,s):
    all_signs,all_slots = [],[]
    for row in rows:
        offset = 0
        signs,slots = [],[]
        for c in row:
            h = (chart[c]+offset)%n
            if h>=k:
                break
            bit = selector[h]
            slots.append(h)
            signs.append(bit)
            offset = (offset + (s if bit else -s))%n
        all_signs.append(signs)
        all_slots.append(slots)
    return all_signs,all_slots


def candidates(rows,signs,n,k,s):
    observations = {}
    for row,turns in zip(rows,signs):
        assert len(row)==len(turns)
        phase = 0
        for c,bit in zip(row,turns):
            observations.setdefault(c,set()).add((phase,bit))
            phase = (phase+s*(2*bit-1))%n
    geometry = {}
    domains = {}
    for c,positions in sorted(observations.items()):
        valid = {}
        geo = []
        for rank in range(n):
            forced = {}
            possible = True
            for phase,bit in positions:
                h = (rank+phase)%n
                if h>=k:
                    break
                if forced.setdefault(h,bit)!=bit:
                    possible = False
            else:
                geo.append(rank)
                if possible:
                    valid[rank] = forced
        geometry[c],domains[c] = geo,valid
    return geometry,domains


def solve(domains,n,k,budget,workers):
    if not all(domains.values()):
        return dict(status='EMPTY_DOMAIN')
    cp = cp_model.CpModel()
    selector = [cp.new_bool_var(f'u{h}') for h in range(k)]
    by_card = {}
    by_rank = [[] for _ in range(n)]
    for c,domain in domains.items():
        by_card[c] = {}
        for r,required in domain.items():
            chosen = cp.new_bool_var(f'q{c}_{r}')
            by_card[c][r] = chosen
            by_rank[r].append(chosen)
            for h,bit in required.items():
                cp.add_implication(chosen,selector[h] if bit else ~selector[h])
        cp.add_exactly_one(by_card[c].values())
    for bucket in by_rank:
        if len(bucket)>1:
            cp.add_at_most_one(bucket)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = workers
    solver.parameters.max_time_in_seconds = budget
    solver.parameters.random_seed = 1196
    z = solver.solve(cp)
    out = dict(status=solver.status_name(z),seconds=solver.wall_time,branches=solver.num_branches)
    if z not in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        return out
    assigned = {c:next(r for r,v in bag.items() if solver.value(v)) for c,bag in by_card.items()}
    bits = [solver.value(v) for v in selector]
    root = assigned.copy()
    for c,r in zip(sorted(set(range(n))-root.keys()),sorted(set(range(n))-set(root.values()))):
        root[c] = r
    out.update(chart=[root[c] for c in range(n)],selector=bits,
               forced_slots=sorted({h for c,r in assigned.items() for h in domains[c][r]}))
    cp.add_bool_or([~by_card[c][r] for c,r in assigned.items()])
    status = solver.solve(cp)
    out['alternate_seen_chart'] = solver.status_name(status)
    return out


def tiny():
    n,k,s = 5,2,2
    rng = random.Random(6196)
    keys = list(itertools.product(itertools.permutations(range(n)),itertools.product((0,1),repeat=k)))
    same = 0
    both = 0
    for i in range(48):
        q,u = rng.choice(keys)
        phase = 0
        signs,row = [],[]
        for h in rng.choices(range(k),k=7):
            row.append(q.index((h-phase)%n))
            signs.append(u[h])
            phase = (phase+s*(2*u[h]-1))%n
        if i%2:
            signs[i%len(row)]^=1
        oracle = {tuple(r[c] for c in sorted(set(row))) for r,b in keys
                  if trace([row],r,b,n,k,s)[0]==[signs]}
        _,dom = candidates([row],[signs],n,k,s)
        answer = solve(dom,n,k,1,1)
        assert (answer['status']=='OPTIMAL')==bool(oracle)
        if oracle:
            assert (answer['alternate_seen_chart']=='OPTIMAL')==(len(oracle)>1)
            same+=1
            both+=len(oracle)>1
    return dict(keys=len(keys),cases=48,feasible=same,nonunique=both)


def main():
    data = CORPUS.read_bytes()
    ct = json.loads(data)
    full = [ct['full'][name] for name in ct['names']]
    assert sum(map(len,full))==1036
    previous = (PREVIOUS/'result.json').read_bytes()
    old = json.loads(previous)
    assert old['corpus_sha256']==digest(data) and old['code_sha256']==digest((PREVIOUS/'run.py').read_bytes())
    inputs = {(r['k'],r['s'],r['raw'],r['stage']):r for r in old['cases']}
    results = dict(corpus_sha256=digest(data),previous_result_sha256=digest(previous),
                   code_sha256=digest(Path(__file__).read_bytes()),tiny=tiny(),cases=[])
    for k,s,raw,stage in inputs:
        if stage!='plant':
            continue
        rows = [row[raw:] for row in full]
        plant_case = inputs[k,s,raw,'plant']
        control,truth = plant(rows,83,k,s,plant_case['seed'])
        assert truth==plant_case['known']
        signs,p = trace(control,**truth,n=83,k=k,s=s)
        assert [len(t) for t in signs]==[len(r) for r in rows]
        projection = inputs[k,s,raw,'project']['plus_counts']
        guess = [[b-a for a,b in zip([0]+ts,ts)] for ts in projection]
        cuts = [len(row)*2//3 for row in rows]
        for label,dataset,turns in [('plant',control,signs),('eyes',rows,guess)]:
            prefix = [row[:n] for row,n in zip(dataset,cuts)]
            selected_trace = [row[:n] for row,n in zip(turns,cuts)]
            geom,dom = candidates(prefix,selected_trace,83,k,s)
            result = solve(dom,83,k,5,16)
            result.update(k=k,s=s,raw=raw,kind=label,cuts=cuts,geometry_sizes={c:len(v) for c,v in geom.items()},
                          domains_sizes={c:len(v) for c,v in dom.items()},
                          trace_sha256=digest(json.dumps(selected_trace).encode()),
                          prefix_sha256=digest(json.dumps(prefix).encode()))
            if 'chart' in result:
                assert trace(prefix,result['chart'],result['selector'],83,k,s)[0]==selected_trace
                decoded,heads = trace(dataset,result['chart'],result['selector'],83,k,s)
                result['readable_reserve'] = sum(len(t)-cut for t,cut in zip(decoded,cuts))
                if label=='plant':
                    result['total_reserve'] = sum(len(t)-cut for t,cut in zip(dataset,cuts))
                    result['true_seen_ranks'] = sum(result['chart'][c]==truth['chart'][c] for c in dom)
                    result['correct_reserve_heads'] = sum(x==y for a,b,cut in zip(heads,p,cuts)
                                                          for x,y in zip(a[cut:],b[cut:]))
            results['cases'].append(result)
            out = HERE/'result.json'
            tmp = out.with_suffix('.tmp')
            tmp.write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')
            tmp.replace(out)
            print(label,k,s,raw,result['status'],result.get('alternate_seen_chart'),
                  result.get('true_seen_ranks'),result.get('correct_reserve_heads'),flush=True)


if __name__=='__main__':
    main()
