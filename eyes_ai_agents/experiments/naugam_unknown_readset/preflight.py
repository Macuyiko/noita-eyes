import itertools as it
import json
import random
import time
import math
from pysat.solvers import Solver
from encode import HERE,ROOT,Circuit,build,values,write,sha,digest,gate,independent_mask,evaluate_extra,verify_clauses
from oracle import encrypt,literal_decode,independent,physical_model


def source(seed,p,readset,s,length,train):
    rng=random.Random(seed);key=rng.sample(range(p),p)
    words=[[rng.choice(readset)for _ in range(length)]for _ in range(3)]
    for i,word in enumerate(words):word[0]=readset[i]
    d=(1-s)%p;rows=encrypt(words,key,(p,d,s,p))
    return dict(seed=seed,parameter=[p,d,s],read_set=readset,key=key,words=words,
                full=rows,train=[r[:train]for r in rows],training_length=train,
                key_sha256=digest(key),words_sha256=digest(words))


def truth(model,n):
    found={abs(v):v>0 for v in model}
    assert all(v in found for v in range(1,n+1))
    return bytearray([0]+[found[v]for v in range(1,n+1)])


def maximum_sets(p):
    return [set(a)for a in it.combinations(range(p),p//2)if independent(a,p)]


def main():
    start=time.monotonic();mask_checks=0;gates=0
    for kind in ['and','or']:
        c=Circuit();a,b=c.var(),c.var();y=gate(c,kind,a,b)
        for bits in it.product([0,1],repeat=3):
            t=bytearray([0,*bits]);expected=(bits[0]&bits[1])if kind=='and'else(bits[0]|bits[1])
            sat=all(any(bool(t[abs(v)])==(v>0)for v in clause)for clause in c.clauses)
            assert sat==(bits[2]==expected);gates+=1
    for p in [3,5,7,9]:
        c=Circuit();active=independent_mask(c,p)
        for bits in it.product([0,1],repeat=p):
            t=bytearray(c.n+1)
            for v,b in zip(active,bits):t[v]=b
            evaluate_extra(c.ops,t)
            observed=all(any(bool(t[abs(v)])==(v>0)for v in clause)for clause in c.clauses)
            assert observed==independent([h for h,b in enumerate(bits)if b],p);mask_checks+=1
    p9=source(870000,9,[0,3,6],2,36,24)
    assert set(c for row in p9['train']for c in row)==set(range(9))
    assert set(h for word in p9['words']for h in word[:24])=={0,3,6}
    assert not any(set(p9['read_set'])<=m for m in maximum_sets(9))
    key=[4,1,3,0,2];words=[[0,2,0,2,2,0],[0,2,2,0,0,2]]
    fixtures=[dict(parameter=[5,0,1],rows=encrypt(words,key,(5,0,1,5)),key=key,inputs=words),
              dict(parameter=[5,0,1],rows=[[0,0]],negative=True),
              dict(parameter=[5,0,1],rows=encrypt([[0]*5],key,(5,0,1,5)),key=key,inputs=[[0]*5]),
              dict(parameter=p9['parameter'],rows=p9['train'],key=p9['key'],inputs=[w[:24]for w in p9['words']])]
    results=[];total=0
    for i,fixture in enumerate(fixtures):
        tag='tiny'+str(i);param=fixture['parameter'];p=param[0];rows=fixture['rows']
        c,schema=build(rows,param);write(tag,c,schema);expected=[]
        if 'key'in fixture:
            t=values(schema,fixture['key'],fixture['inputs']);verify_clauses(c.clauses,t);physical_model(schema,t)
            (HERE/(tag+'_known.bin')).write_bytes(t)
        anchor=rows[0][0];others=[c for c in range(p)if c!=anchor]
        for tail in it.permutations(others):
            key=(anchor,*tail);total+=1
            decoded=literal_decode(rows,key,param)
            if decoded is not None:expected.append(tuple(key))
            if time.monotonic()-start>180:raise RuntimeError('Small validation guard')
        actual=[];mask_counts=[]
        with Solver(name='cadical195',bootstrap_with=c.clauses)as solver:
            while solver.solve():
                t=truth(solver.get_model(),schema['variables']);verify_clauses(c.clauses,t)
                physical=physical_model(schema,t);key=tuple(physical['key']);actual.append(key)
                mask_counts.append((len(physical['used_read_set']),len(physical['read_set'])))
                assert key in expected
                if time.monotonic()-start>180:raise RuntimeError('Small SAT enumeration guard')
                solver.add_clause([-v if t[v]else v for bits in schema['root']for v in bits])
        assert len(actual)==len(set(actual))and set(actual)==set(expected)
        maxsets=maximum_sets(p)
        extensible=sum(any({h for word in literal_decode(rows,key,param)for h in word}<=m for m in maxsets)for key in actual)
        rec=dict(tag=tag,fixture=fixture,valid_keys=[list(k)for k in sorted(actual)],
                 root_permutations_checked=math.factorial(p-1),maximum_readset_feasible_roots=extensible,
                 returned_mask_counts=mask_counts,variables=schema['variables'],clauses=schema['clauses'])
        results.append(rec);print('TINY',tag,'ROOTS',len(expected),'MAXIMUM-EXTENSIBLE',extensible,flush=True)
    # Gauge anchoring reduces the root space by p, without key hints.
    assert total==3*24+40320
    assert results[1]['valid_keys']==[]
    (HERE/'tiny_source.json').write_text(json.dumps(p9,indent=2)+'\n')
    paths=[HERE/x for x in ['PLAN.md','core.py','core_oracle.py','encode.py','oracle.py','preflight.py','tiny_source.json']]
    paths+=list(HERE.glob('tiny*.cnf'))+list(HERE.glob('tiny*_schema.json'))
    (HERE/'preflight.json').write_text(json.dumps(dict(status='PASS',cases=results,root_permutations_checked=total,
        mask_assignments_checked=mask_checks,gate_assignments_checked=gates,seconds=time.monotonic()-start,
        actual_fitted=False,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}),indent=2)+'\n')


if __name__=='__main__':main()
