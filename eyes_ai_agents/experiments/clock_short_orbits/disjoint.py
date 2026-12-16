from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
from itertools import permutations
import json
from math import ceil
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from ortools.sat.python import cp_model
from run import HERE, NODES, SECONDS, docker, literal_times, serialize, tiny_cases


def request(where,queries):
    failed=[]
    for occ,l,width in queries:
        small=serialize([(occ,l)]).decode().splitlines()
        failed.extend([*small[1:],str(width)])
    payload=('\n'.join([str(len(queries)),*failed])+'\n').encode()
    (where/'cases').write_bytes(payload)
    docker(where,'/w/eligible','cases','out',NODES,SECONDS,timeout=35+SECONDS*len(queries))
    rows=[]
    for (occ,l,width),line in zip(queries,(where/'out').read_text().splitlines(),strict=True):
        L,k,finished,tested,canonical,matches,lo,hi=map(int,line.split())
        assert (L,k)==(l,width)
        permits=lo|(hi<<64)
        rows.append(dict(length=l,heads=k,complete=bool(finished),tests=tested,canonical=canonical,
                         discovered_matching_sets=matches,labels=[i for i in range(len(occ)) if permits&(1<<i)]))
    return rows,sha256(payload).hexdigest()


def types_for(census,lower,n,limit):
    relevant={}
    for r in census:
        relevant[r['length'],r['heads']]=r
    out=[]
    for l in range(1,limit+1):
        discovered=set()
        for width in range(lower[l],l+1):
            r=relevant.get((l,width))
            occupied=tuple(r['labels']) if r and r['complete'] else tuple(range(n))
            if occupied and occupied not in discovered:
                out.append((l,width,occupied))
                discovered.add(occupied)
            if len(occupied)==n:
                break
    return out


def allocation(types,n,limit,minimum=None):
    # Group labels with the same admissible types to remove exchange symmetries.
    memberships=Counter(tuple(i for i,(_,_,labels) in enumerate(types) if c in labels)
                        for c in range(n))
    assert all(memberships)
    m=cp_model.CpModel()
    pools=[m.new_int_var(0,n//l,f'copies_{i}') for i,(l,_,_) in enumerate(types)]
    by_type=[[] for _ in types]
    grouped=[]
    for g,(allowed,multiplicity) in enumerate(memberships.items()):
        options={i:m.new_int_var(0,multiplicity,f'group_{g}_type_{i}') for i in allowed}
        m.add(sum(options.values())==multiplicity)
        for i,item in options.items():
            by_type[i].append(item)
        grouped.append(options)
    for i,(l,_,_) in enumerate(types):
        m.add(sum(by_type[i])==l*pools[i])
    cost=sum(k*pools[i] for i,(_,k,_) in enumerate(types))
    if minimum is not None:
        m.add(cost>=minimum)
    m.minimize(cost)
    solver=cp_model.CpSolver()
    solver.parameters.num_workers=16
    solver.parameters.max_time_in_seconds=30
    response=solver.solve(m)
    info=dict(max_length=limit,status=solver.status_name(response),types=len(types),
              groups=len(grouped),best_lower=ceil(solver.best_objective_bound-1e-8))
    if response in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        compiled=[]
        for i,(l,k,labels) in enumerate(types):
            number=solver.value(pools[i])
            if number:
                compiled.append([l,k,number,labels])
        info.update(relaxed_heads=round(solver.objective_value),types_used=compiled)
    return info


def main():
    blob=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    original=json.loads(blob)['full']
    assert sum(map(len,original.values()))==1036
    base=(HERE/'result.json').read_bytes()
    previous=json.loads(base)
    assert previous['corpus_sha256']==sha256(blob).hexdigest()
    sources={name:(HERE/name).read_bytes() for name in ('orbit.cpp','eligible.cpp')}
    assert previous['source_sha256']==sha256(sources['orbit.cpp']).hexdigest()
    recovered=[r for r in previous['trials'] if r['status']=='FIT']
    assert len(recovered)==44
    shapes=[literal_times([r[s:] for r in original.values()],83) for s in (0,1)]
    tests=[]
    for occ,l,minimum in tiny_cases():
        cap=min(l,minimum+1)
        valid=set()
        for order in permutations(range(len(occ)),l):
            if len({(q-t)%l for q,c in enumerate(order) for t in occ[c]})<=cap:
                valid.update(order)
        tests.append((occ,l,cap,valid))
    result=[]
    with TemporaryDirectory(prefix='eyes-orbit-eligibility-') as tmp:
        home=Path(tmp)
        for name,body in sources.items():
            (home/name).write_bytes(body)
        docker(home,'g++','-std=c++17','-O3','-Wall','eligible.cpp','-o','eligible',timeout=35)
        check,test_hash=request(home,[(o,l,k) for o,l,k,_ in tests])
        assert all(r['complete'] and set(r['labels'])==valid
                   for r,(_,_,_,valid) in zip(check,tests,strict=True))
        control_facts=[]
        for p in previous['controls']:
            occ=literal_times(p['rows'],83)
            jobs=[(occ,len(q['deck']),len(q['heads'])) for q in p['pools']]
            checked,key=request(home,jobs)
            for r,pile in zip(checked,p['pools'],strict=True):
                assert r['complete'] and set(pile['deck'])<=set(r['labels'])
            control_facts.append(dict(sha256=key,observed=checked))

        def batch(i,subset):
            place=home/f'branch{i}'
            place.mkdir()
            shutil.copyfile(home/'eligible',place/'eligible')
            q=[(shapes[s],l,k) for s,l,k in subset]
            responses,inputs=request(place,q)
            return dict(input_sha256=inputs,rows=[dict(offset=s,**r)
                                for (s,l,k),r in zip(subset,responses,strict=True)])

        params=[(r['offset'],r['length'],k) for r in recovered
                for k in range(r['lower'],min(r['length'],r['lower']+3))]
        bundles=[params[i::10] for i in range(10)]
        with ThreadPoolExecutor(max_workers=10) as pool:
            pending=[pool.submit(batch,i,job) for i,job in enumerate(bundles)]
            for item in as_completed(pending):
                result.append(item.result())
        print('eligible types',len(params),flush=True)

    extension=[r for group in result for r in group['rows']]
    outcomes=[]
    for start in (0,1):
        lower={r['length']:r['lower'] for r in recovered if r['offset']==start}
        for maximum in (10,16,22):
            types=types_for([r for r in extension if r['offset']==start],lower,83,maximum)
            basic=previous['partitions'][start][maximum-1]['lower']
            query=allocation(types,83,maximum,minimum=basic)
            outcomes.append(dict(offset=start,**query))
            print(start,{k:v for k,v in query.items() if k!='types_used'},flush=True)
    output=dict(corpus_sha256=sha256(blob).hexdigest(),prior_sha256=sha256(base).hexdigest(),
                source_sha256={k:sha256(v).hexdigest() for k,v in sources.items()},
                code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),tiny=len(check),
                tiny_input_sha256=test_hash,controls=control_facts,batches=result,outcomes=outcomes)
    (HERE/'disjoint.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
