import hashlib
import itertools
import json
import random
import time
from pathlib import Path

import ortools
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
TRAIN=['E1','W1','E2','E4','W4','E5'];EVAL=['W2','E3','W3']
WINDOWS=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),
         ('E4',68,'W4',71,34),('E1',33,'W1',33,17)]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def object_hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def save(path,value):
    path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')


def encode(initial,m,codes):
    L=len(initial)-m;A=initial[:L];H=initial[L:];out=[]
    for p in codes:
        out.append(A[p]);A[p],H[p]=H[p],A[p];A=A[1:]+A[:1]
    return out


def decode(initial,m,row):
    L=len(initial)-m;A=initial[:L];H=initial[L:];codes=[]
    for t,c in enumerate(row):
        if c not in A[:m]:
            return dict(valid=False,failure=t,codes=codes)
        p=A.index(c);codes.append(p);A[p],H[p]=H[p],A[p];A=A[1:]+A[:1]
    return dict(valid=True,codes=codes)


def ties(h):
    return [((a,s+i-h),(b,t+i-h)) for a,s,b,t,n in WINDOWS for i in range(1,n)]


def build(rows,n,m,equalities):
    started=time.monotonic();L=n-m;model=cp_model.CpModel()
    positions=[(p,t) for p,row in rows.items() for t in range(len(row))]
    parent={x:x for x in positions}
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    def join(a,b):
        parent[root(a)]=root(b)
    for a,b in equalities:
        join(a,b)
    # Unique inverse: identical ciphertext prefixes from one initial state
    # necessarily identify the same inputs, independently of word hypotheses.
    prefixes={}
    for p,row in rows.items():
        prefix=[]
        for t,c in enumerate(row):
            prefix.append(c);key=tuple(prefix)
            if key in prefixes:
                join((p,t),prefixes[key])
            else:
                prefixes[key]=(p,t)
    variables={r:model.new_int_var(0,m-1,'') for r in {root(x) for x in positions}}
    inputs={x:variables[root(x)] for x in positions}
    phase={}
    for p,t in positions:
        a=model.new_int_var(0,L-1,'');phase[p,t]=a
        model.add_allowed_assignments([inputs[p,t],a],[(j,(j+t)%L) for j in range(m)])
    origin=[model.new_int_var(0,n-1,'') for c in range(n)]
    model.add_all_different(origin)
    active=[model.new_bool_var('') for c in range(n)]
    for c in range(n):
        model.add(origin[c]<L).only_enforce_if(active[c])
        model.add(origin[c]>=L).only_enforce_if(active[c].Not())
    counts=dict(first=0,repeats=0,comparisons=0)
    for p,row in rows.items():
        ps=[inputs[p,t] for t in range(len(row))]
        phases=[phase[p,t] for t in range(len(row))]
        last={}
        for t,c in enumerate(row):
            at=phase[p,t]
            if c in last:
                u=last[c];counts['repeats']+=1
                if t-u<2:
                    model.add_bool_or([]);last[c]=t;continue
                s=model.new_int_var(u+1,t-1,'')
                model.add_element(s,ps,inputs[p,u]);model.add_element(s,phases,at)
                if t-u<=L-m+1:
                    model.add(inputs[p,u]-inputs[p,t]>=1)
                    model.add(inputs[p,u]-inputs[p,t]<=t-u-1)
                for v in range(u+1,t):
                    before=model.new_bool_var('');after=model.new_bool_var('')
                    model.add(s>v).only_enforce_if(before);model.add(s<=v).only_enforce_if(before.Not())
                    model.add(s<v).only_enforce_if(after);model.add(s>=v).only_enforce_if(after.Not())
                    model.add(ps[v]!=inputs[p,u]).only_enforce_if(before)
                    model.add(phases[v]!=at).only_enforce_if(after)
                    counts['comparisons']+=2
            else:
                counts['first']+=1
                if t==0:
                    model.add(active[c]==1);model.add(origin[c]==at)
                else:
                    model.add(origin[c]==at).only_enforce_if(active[c])
                    s=model.new_int_var(0,t-1,'')
                    released_p=model.new_int_var(0,m-1,'');released_a=model.new_int_var(0,L-1,'')
                    model.add_element(s,ps,released_p);model.add_element(s,phases,released_a)
                    model.add(origin[c]==L+released_p).only_enforce_if(active[c].Not())
                    model.add(released_a==at).only_enforce_if(active[c].Not())
                    for v in range(t):
                        model.add(phases[v]!=at).only_enforce_if(active[c])
                        before=model.new_bool_var('');after=model.new_bool_var('')
                        model.add(s>v).only_enforce_if(before);model.add(s<=v).only_enforce_if(before.Not())
                        model.add(s<v).only_enforce_if(after);model.add(s>=v).only_enforce_if(after.Not())
                        model.add(ps[v]!=released_p).only_enforce_if([active[c].Not(),before])
                        model.add(phases[v]!=at).only_enforce_if([active[c].Not(),after])
                        counts['comparisons']+=2
            last[c]=t
    counts.update(input_classes=len(variables),build_seconds=time.monotonic()-started)
    return model,origin,inputs,counts


def fit(rows,n,m,equalities,wall):
    model,origin,inputs,counts=build(rows,n,m,equalities)
    validation=model.validate();assert validation=='',validation
    print('BUILT',len(rows),sum(map(len,rows.values())),counts,flush=True)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1
    solver.parameters.random_seed=631;solver.parameters.max_time_in_seconds=wall
    status=solver.solve(model)
    out=dict(status=solver.status_name(status),counts=counts,wall_seconds=solver.wall_time,
             conflicts=solver.num_conflicts,branches=solver.num_branches,
             wall_limit=wall,workers=1,seed=631,response_stats=solver.response_stats())
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        positions=[solver.value(x) for x in origin];initial=[None]*n
        for c,i in enumerate(positions):
            initial[i]=c
        codes={p:[solver.value(inputs[p,t]) for t in range(len(row))] for p,row in rows.items()}
        assert all(encode(initial,m,codes[p])==row for p,row in rows.items())
        assert all(decode(initial,m,row)==dict(valid=True,codes=codes[p]) for p,row in rows.items())
        assert all(codes[a][s]==codes[b][t] for (a,s),(b,t) in equalities)
        out.update(initial=initial,origin=positions,codes=codes,key_sha256=object_hash(initial))
    return out


def tiny():
    results=[]
    for i in range(16):
        rng=random.Random(631100+i);initial=rng.sample(range(5),5)
        if i<8:
            rows={p:encode(initial,2,[rng.randrange(2) for _ in range(6)]) for p in 'abc'}
        else:
            rows={}
            for p in 'abc':
                row=[]
                for _ in range(6):
                    row.append(rng.choice([c for c in range(5) if not row or c!=row[-1]]))
                rows[p]=row
        compatible=[]
        for deck in itertools.permutations(range(5)):
            if all(decode(list(deck),2,row)['valid'] for row in rows.values()):
                compatible.append(list(deck))
        answer=fit(rows,5,2,[],2)
        assert answer['status'] in ('OPTIMAL','FEASIBLE','INFEASIBLE')
        assert ('initial' in answer)==bool(compatible)
        if 'initial' in answer:
            assert answer['initial'] in compatible
        results.append(dict(seed=631100+i,rows=rows,oracle_count=len(compatible),fit=answer))
    save(HERE/'tiny.json',results)


def source(seed,lengths):
    rng=random.Random(seed);m=37;initial=rng.sample(range(83),83)
    positions=[(p,t) for p in NAMES for t in range(lengths[p])];parent={x:x for x in positions}
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    for a,b in ties(1):
        parent[root(a)]=root(b)
    values={root(x):rng.randrange(m) for x in positions}
    codes={p:[values[root((p,t))] for t in range(lengths[p])] for p in NAMES}
    rows={p:encode(initial,m,codes[p]) for p in NAMES}
    return dict(seed=seed,m=m,h=1,initial=initial,codes=codes,rows=rows,
                source_sha256=object_hash(rows),input_sha256=object_hash(codes),
                key_sha256=object_hash(initial))


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert len(full)==9 and sum(map(len,full.values()))==1036
    lengths={p:len(full[p])-1 for p in NAMES}
    tiny();results=[]
    for seed in (631000,631001):
        generated=source(seed,lengths);save(HERE/f'source_{seed}.json',generated)
        training={p:generated['rows'][p] for p in TRAIN}
        train_ties=ties(1)
        assert all(a in training and b in training for (a,_),(b,_) in train_ties)
        save(HERE/f'input_{seed}.json',dict(rows=training,n=83,m=37,equalities=train_ties))
        answer=fit(training,83,37,train_ties,300)
        save(HERE/f'fit_{seed}.json',answer)  # freeze BEFORE reserved decoding
        if 'initial' in answer:
            predicted={p:decode(answer['initial'],37,generated['rows'][p]) for p in EVAL}
            correct=sum(sum(a==b for a,b in zip(predicted[p]['codes'],generated['codes'][p])) for p in EVAL)
            valid=sum(len(predicted[p]['codes']) for p in EVAL)
            evaluation=dict(predictions=predicted,correct=correct,valid=valid,total=360,
                            initial_coordinates_correct=sum(a==b for a,b in zip(answer['initial'],generated['initial'])))
            passed=correct==valid==360 and all(x['valid'] for x in predicted.values())
        else:
            evaluation=None;passed=False
        results.append(dict(seed=seed,fit_file=f'fit_{seed}.json',evaluation=evaluation,gate_passed=passed))
        print('GATE',seed,answer['status'],passed,evaluation and (evaluation['correct'],evaluation['valid']),flush=True)
        if not passed:
            break
    files=[ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__),Path(cp_model.__file__)]
    receipt=dict(hashes={str(p):sha(p) for p in files},ortools_version=ortools.__version__,
                 coordinates='zero-based header-inclusive half-open; payload=raw-1',
                 target_symbols_loaded=1036,target_fits=0,train=TRAIN,evaluation=EVAL,
                 results=results,gate_passed=len(results)==2 and all(x['gate_passed'] for x in results))
    save(HERE/'result.json',receipt)


if __name__=='__main__':
    main()
