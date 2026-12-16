import itertools as it
import json
import random
import time
from pysat.solvers import Solver
from encode import HERE,ROOT,Circuit,build,values,write,sha,verify_clauses
from oracle import encrypt,literal_decode,physical_model


def truth(model,n):
    found={abs(v):v>0 for v in model};assert all(v in found for v in range(1,n+1))
    return bytearray([0]+[found[v]for v in range(1,n+1)])


def main():
    start=time.monotonic();local=0;cases=[]
    for constant in [0,1]:
        c=Circuit();hq,hp,partner,original=[c.var()for _ in range(4)]
        y=c.direct_swap(hq,hp,partner,original,constant)
        for bits in it.product([0,1],repeat=5):
            if bits[0]and bits[1]:continue
            t=[0,*bits];expected=bits[2]if bits[0]else constant if bits[1]else bits[3]
            valid=all(any(bool(t[abs(v)])==(v>0)for v in clause)for clause in c.clauses)
            assert valid==(bits[4]==expected);local+=1
    assert local==48
    for s in range(5):
        p=5;d=(1-s)%p;rng=random.Random(872000+s);key=rng.sample(range(p),p)
        words=[[rng.choice([0,2])for _ in range(9)]for _ in range(3)]
        for i,w in enumerate(words):w[0]=[0,2][i%2]
        cases.append(dict(parameter=[p,d,s],key=key,inputs=words,rows=encrypt(words,key,(p,d,s,p))))
        cases.append(dict(parameter=[p,d,s],rows=[[0,0]],negative=True))
    rng=random.Random(872007);key=rng.sample(range(7),7)
    words=[[rng.choice([0,2,4])for _ in range(12)]for _ in range(3)]
    for i,w in enumerate(words):w[0]=[0,2,4][i]
    cases.append(dict(parameter=[7,6,2],key=key,inputs=words,rows=encrypt(words,key,(7,6,2,7))))
    previous=ROOT/'experiments/naugam_unknown_readset/preflight.json';old=json.loads(previous.read_bytes())
    case9=old['cases'][-1];assert case9['tag']=='tiny3'
    cases.append(case9['fixture'])
    results=[];total=0
    for i,fixture in enumerate(cases):
        tag='tiny'+str(i);p=fixture['parameter'][0];rows=fixture['rows'];c,schema=build(rows,fixture['parameter']);write(tag,c,schema)
        if 'key'in fixture:
            t=values(schema,fixture['key'],fixture['inputs']);verify_clauses(c.clauses,t);physical_model(schema,t)
            (HERE/(tag+'_known.bin')).write_bytes(t)
        expected=[];anchor=rows[0][0];checked=0
        for tail in it.permutations([x for x in range(p)if x!=anchor]):
            key=[anchor,*tail];checked+=1;total+=1
            if literal_decode(rows,key,fixture['parameter'])is not None:expected.append(key)
            if time.monotonic()-start>180:raise RuntimeError('Preflight180s guard')
        actual=[]
        with Solver(name='cadical195',bootstrap_with=c.clauses)as solver:
            while solver.solve():
                t=truth(solver.get_model(),schema['variables']);verify_clauses(c.clauses,t)
                physical=physical_model(schema,t);actual.append(physical['key']);assert physical['key']in expected
                solver.add_clause([-v if t[v]else v for bits in schema['root']for v in bits])
                if time.monotonic()-start>180:raise RuntimeError('SAT enumeration180s guard')
        assert sorted(actual)==expected
        if i==len(cases)-1:assert expected==case9['valid_keys']
        rec=dict(tag=tag,fixture=fixture,valid_keys=expected,root_permutations_checked=checked,
            variables=schema['variables'],clauses=schema['clauses'])
        results.append(rec);print('EXACT',tag,'KEYS',len(expected),'ROOTS',checked,flush=True)
    assert total==41280
    paths=[HERE/name for name in ['PLAN.md','core.py','encode.py','oracle.py','core_oracle.py','preflight.py']]+[previous]
    paths+=list(HERE.glob('tiny*.cnf'))+list(HERE.glob('tiny*_schema.json'))
    (HERE/'preflight.json').write_text(json.dumps(dict(status='PASS',cases=results,root_permutations_checked=total,
        local_guarded_truth_rows=local,seconds=time.monotonic()-start,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}),indent=2)+'\n')


if __name__=='__main__':main()
