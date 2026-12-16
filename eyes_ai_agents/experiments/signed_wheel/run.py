import hashlib
import itertools
import json
import random
from functools import lru_cache
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
CORPUS = HERE.parents[1]/'data/corpus.json'


def sha(data):
    return hashlib.sha256(data).hexdigest()


@lru_cache(None)
def allowed(n,k,s,d):
    return tuple(j for j in range(d+1) if min(x:=(s*(2*j-d))%n,n-x)<k)


def repeats(rows):
    for i,row in enumerate(rows):
        earlier = {}
        for j,c in enumerate(row):
            for prev in earlier.get(c,()):
                yield i,prev,j,c
            earlier.setdefault(c,[]).append(j)


def graph_offsets(n,s,d):
    reachable = {0}
    for _ in range(d):
        reachable = {(x+e)%n for x in reachable for e in (-s,s)}
    return reachable


def oracle():
    checks = 0
    for n in (5,7,11):
        for k in range(2,n//2+1):
            for s in range(k,n//2+1):
                for d in range(1,9):
                    admissible = set()
                    for word in itertools.product((-1,1),repeat=d):
                        for h in range(k):
                            if (h+s*sum(word))%n<k:
                                admissible.add(word.count(1))
                                break
                    assert admissible==set(allowed(n,k,s,d))
                    checks+=1
    return checks


def walk_replay(rows,chart,selector,n,k,s):
    assert sorted(chart)==list(range(n)) and len(selector)==k
    for row in rows:
        deck = [None]*n
        for card,rank in enumerate(chart):
            deck[rank] = card
        for card in row:
            h = deck.index(card)
            if h>=k:
                return False
            q = (s if selector[h] else -s)%n
            deck = deck[-q:]+deck[:-q]
    return True


def plant(rows,n,k,s,seed):
    rng = random.Random(seed)
    deck = rng.sample(range(n),n)
    chart = [deck.index(c) for c in range(n)]
    selector = [rng.randrange(2) for _ in range(k)]
    state = {(): ((), 0)}
    used = {}
    for row in rows:
        for t in range(1,len(row)+1):
            child = tuple(row[:t])
            if child in state:
                continue
            out,phase = state[child[:-1]]
            sibling = used.setdefault(child[:-1],set())
            h = rng.choice([j for j in range(k) if j not in sibling])
            sibling.add(h)
            symbol = deck[(h-phase)%n]
            state[child] = out+(symbol,), (phase+(s if selector[h] else -s))%n
    output = [state[tuple(row)][0] for row in rows]
    assert walk_replay(output,chart,selector,n,k,s)
    assert all(a!=b for row in output for a,b in zip(row,row[1:]))
    return output,dict(chart=chart,selector=selector)


def solve(rows,n,k,s,exact,seconds,log):
    m = cp_model.CpModel()
    tree = {(): 0}
    for row in rows:
        for i in range(1,len(row)+1):
            prefix = tuple(row[:i])
            if prefix not in tree:
                tree[prefix] = m.new_int_var(0,i,f'plus_{len(tree)}')
    if exact:
        chart = [m.new_int_var(0,n-1,f'label_{c}') for c in range(n)]
        m.add_all_different(chart)
        direction = [m.new_bool_var(f'head_{h}_plus') for h in range(k)]
    for i,(node,count) in enumerate(tree.items()):
        if not node:
            continue
        before = tree[node[:-1]]
        if not exact:
            m.add_linear_constraint(count-before,0,1)
            continue
        bit = m.new_bool_var(f'direction_{i}')
        m.add(count==before+bit)
        head = m.new_int_var(0,k-1,f'h_{i}')
        m.add_element(head,direction,bit)
        t=len(node)-1
        loops = m.new_int_var(-t-1,t+1,f'turns_{i}')
        m.add(head==chart[node[-1]]+s*(2*before-t)-n*loops)
    # Include every repeated-label pair, with duplicate constraints across the trie shared.
    seen = set()
    for panel,a,b,_ in repeats(rows):
        left,right = tuple(rows[panel][:a]),tuple(rows[panel][:b])
        if (left,right) in seen:
            continue
        seen.add((left,right))
        options = allowed(n,k,s,b-a)
        assert options
        m.add_linear_expression_in_domain(tree[right]-tree[left],cp_model.Domain.from_values(options))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.num_search_workers = 16
    solver.parameters.random_seed = 1195
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    output = []
    solver.log_callback = output.append
    status = solver.solve(m)
    log.write_text('\n'.join(output),encoding='utf-8')
    result = dict(status=solver.status_name(status),seconds=solver.wall_time,branches=solver.num_branches,
                  conflicts=solver.num_conflicts,repeat_constraints=len(seen),edges=len(tree)-1,
                  log_sha256=sha(log.read_bytes()))
    if status in (cp_model.FEASIBLE,cp_model.OPTIMAL):
        if exact:
            key = dict(chart=[solver.value(v) for v in chart],selector=[solver.value(v) for v in direction])
            assert walk_replay(rows,**key,n=n,k=k,s=s)
            result['key'] = key
        else:
            traces = [[int(solver.value(tree[tuple(row[:i])])) for i in range(1,len(row)+1)] for row in rows]
            assert all(b-a in (0,1) for trace in traces for a,b in zip([0]+trace,trace))
            for panel,a,b,_ in repeats(rows):
                points = [0]+traces[panel]
                assert points[b]-points[a] in allowed(n,k,s,b-a)
            result['plus_counts'] = traces
    return result


def main():
    payload = CORPUS.read_bytes()
    ct = json.loads(payload)
    panels = [ct['full'][v] for v in ct['names']]
    assert sum(map(len,panels))==1036
    result = dict(corpus_sha256=sha(payload),code_sha256=sha(Path(__file__).read_bytes()),
                  oracle=oracle(),cases=[])

    def save():
        output = HERE/'result.json'
        staged = output.with_suffix('.tmp')
        staged.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        staged.replace(output)

    survivors = []
    for k in (27,37):
        for s in range(k,42):
            for raw in (0,1):
                rows = [p[raw:] for p in panels]
                base = dict(k=k,s=s,raw=raw)
                gaps = sorted((b-a,i,a+raw,b+raw,c) for i,a,b,c in repeats(rows) if not allowed(83,k,s,b-a))
                if gaps:
                    for d,i,a,b,c in gaps:
                        assert panels[i][a]==panels[i][b]==c
                        assert graph_offsets(83,s,d).isdisjoint({x%83 for x in range(1-k,k)})
                    result['cases'].append(dict(**base,stage='gap',status='EXCLUDED_GAP',
                                                violations=len(gaps),first=gaps[0]))
                    print('gap',k,s,raw,len(gaps),gaps[0],flush=True)
                else:
                    label = f'project_{k}_{s}_{raw}'
                    report = solve(rows,83,k,s,False,8,HERE/(label+'.log'))
                    result['cases'].append(dict(**base,stage='project',label=label,**report))
                    print(label,report['status'],report['seconds'],flush=True)
                    if report['status']!='INFEASIBLE':
                        survivors.append((k,s,raw,rows))
                save()
    for k,s,raw,rows in survivors:
        seed = 1195000+k*100+s*2+raw
        control,known = plant(rows,83,k,s,seed)
        for kind,dataset in [('plant',control),('eyes',rows)]:
            label = f'{kind}_{k}_{s}_{raw}'
            report = solve(dataset,83,k,s,True,15,HERE/(label+'.log'))
            result['cases'].append(dict(k=k,s=s,raw=raw,stage=kind,label=label,
                                        data_sha256=sha(json.dumps(dataset).encode()),
                                        known=known if kind=='plant' else None,seed=seed,**report))
            save()
            print(label,report['status'],report['seconds'],flush=True)
            if kind=='plant' and 'key' not in report:
                break


if __name__=='__main__':
    main()
