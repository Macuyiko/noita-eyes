import hashlib
import itertools
import json
from pathlib import Path
import random
from ortools.sat.python import cp_model
import rank_model

HERE = Path(__file__).resolve().parent


def physical(initial,word):
    n = len(initial); deck = list(initial)
    out = []; snapshots = []
    for p in word:
        if p < n:
            out.append(deck[p])
            deck[0],deck[p] = deck[p],deck[0]
        else:
            out.append(p)
        snapshots.append(deck[:])
    return out,snapshots


def anchored(outputs,n,anchor):
    root = outputs[anchor]
    head = root; previous = {root:anchor}; trace = {}
    for t in range(anchor+1,len(outputs)):
        c = outputs[t]
        if c >= n:
            trace[t] = n; continue
        assert c != head
        if c not in previous:
            trace[t] = c
        else:
            u = next(s for s in range(previous[c]+1,len(outputs)) if outputs[s] < n)
            assert u < t
            trace[t] = trace[u]
        previous[c] = t
        head = c
    return list(trace.values())


def run():
    digest = hashlib.sha256(); dual_digest = hashlib.sha256(); count = 0
    for n in (2,3,4):
        for initial in itertools.permutations(range(n)):
            for word in itertools.product(range(1,n+2),repeat=4):
                out,snapshots = physical(initial,word)
                for a in range(4):
                    if word[a] >= n:
                        continue
                    trace = anchored(out,n,a)
                    assert trace == [snapshots[a][p] if p < n else n for p in word[a+1:]]
                    previous_heads = {}; head = out[a]; recovered = []
                    for rank,c in zip(trace,out[a+1:],strict=True):
                        if rank == n:
                            recovered.append(n); continue
                        decoded = previous_heads.get(rank,rank)
                        assert decoded == c
                        recovered.append(decoded)
                        previous_heads[rank] = head
                        head = c
                    dual_digest.update(bytes([n,*initial,*word,a,*out,*trace,*recovered]))
                    digest.update(bytes([n,*initial,*word,a,*out,*trace])); count += 1
    rng = random.Random(708)
    cases = []
    for j in range(64):
        n = 2+j%3
        initial = rng.sample(range(n),n)
        word = [1]+[rng.randrange(1,n+2) for _ in range(8)]
        if j < 32:
            word[5:8] = word[1:4]
        out,snapshots = physical(initial,word)
        trace = anchored(out,n,0)
        expected = all(trace[a-2] == trace[b-2] for a,b in ((2,6),(3,7),(4,8)))
        row = [0]+[3*c if c < n else 3*n+c-n for c in out]
        model = cp_model.CpModel()
        values = [model.new_constant(x//3 if x < 3*n else n) for x in range(3*n+2)]
        membership = []
        for b in range(n+1):
            flags = []
            for x in range(3*n+2):
                f = model.new_bool_var(f'member{b}_{x}')
                model.add(f == int((x//3 if x < 3*n else n) == b))
                flags.append(f)
            membership.append(flags)
        histories = rank_model.add_history(model,values,membership,{'T':row},n,[('T',1,[(2,6),(3,7),(4,8)])])
        solver = cp_model.CpSolver()
        solver.parameters.num_search_workers = 1
        solver.parameters.random_seed = 708
        solver.parameters.max_time_in_seconds = 5
        status = solver.solve(model)
        assert status in (cp_model.OPTIMAL,cp_model.INFEASIBLE)
        assert (status == cp_model.OPTIMAL) == expected
        if expected:
            assert [solver.value(v) for v in histories[0]['trace'].values()] == trace[:7]
        cases.append({'n':n,'initial':initial,'word':word,'outputs':out,'row':row,
                      'expected':expected,'status':solver.status_name(status),
                      'branches':solver.num_branches,'conflicts':solver.num_conflicts,'native_seconds':solver.wall_time})
    (HERE/'rank_cases.json').write_text(json.dumps(cases,indent=2)+'\n')
    result = {'anchored_cases':count,'receipt_sha256':digest.hexdigest(),'inverse_receipt_sha256':dual_digest.hexdigest(),
              'native_cases':len(cases),'compatible':sum(c['expected'] for c in cases)}
    print('rank calibration',json.dumps(result),flush=True)
    return result
