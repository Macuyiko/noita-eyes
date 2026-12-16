import itertools as it,json,random,time
from pysat.solvers import Solver
import fixed_core
from encode import HERE,ROOT,build,values,write,sha,verify_clauses
from oracle import encrypt,literal_decode,physical_model


def assignment(model,n):
    found={abs(x):x>0 for x in model};assert all(v in found for v in range(1,n+1))
    return bytearray([0]+[found[v]for v in range(1,n+1)])


def main():
    started=time.monotonic();fixtures=[]
    for s in range(5):
        p,k=5,2;d=(2-s)%p;rng=random.Random(880000+s);key=rng.sample(range(p),p)
        words=[[rng.randrange(k)for _ in range(8)]for _ in range(3)]
        words[0][0]=1
        fixtures.append(dict(parameter=[p,d,s,k],key=key,words=words,rows=encrypt(words,key,(p,d,s,k))))
        fixtures.append(dict(parameter=[p,d,s,k],rows=[[0,0]],negative=True))
    rng=random.Random(880007);key=rng.sample(range(7),7);words=[[rng.randrange(3)for _ in range(12)]for _ in range(3)];words[0][0]=2
    fixtures.extend([dict(parameter=[7,2,1,3],key=key,words=words,rows=encrypt(words,key,(7,2,1,3))),
                     dict(parameter=[7,2,1,3],rows=[[0,0]],negative=True)])
    reports=[];total=0
    for i,case in enumerate(fixtures):
        tag='tiny'+str(i);param=case['parameter'];c,schema=build(case['rows'],param)
        old,oldschema=fixed_core.build(case['rows'],param)
        assert c.clauses[:len(old.clauses)]==old.clauses
        for field in ['root','heads','edges','paths','states']:assert schema[field]==oldschema[field]
        assert schema['operations'][:len(oldschema['operations'])]==oldschema['operations']
        write(tag,c,schema)
        if 'key'in case:
            t=values(schema,case['key'],case['words']);verify_clauses(c.clauses,t);physical_model(schema,t)
            assert case['words'][0][0]>0;(HERE/(tag+'_known.bin')).write_bytes(t)
        expected=[];nonzero=0
        for key in it.permutations(range(param[0])):
            total+=1;decoded=literal_decode(case['rows'],key,param)
            if decoded is not None:
                expected.append(list(key));nonzero+=decoded[0][0]!=0
            if time.monotonic()-started>180:raise RuntimeError('Small guard180s')
        found=[]
        with Solver(name='cadical195',bootstrap_with=c.clauses)as solver:
            while solver.solve():
                t=assignment(solver.get_model(),schema['variables']);verify_clauses(c.clauses,t)
                phys=physical_model(schema,t);found.append(phys['key'])
                solver.add_clause([-v if t[v]else v for bits in schema['root']for v in bits])
                if time.monotonic()-started>180:raise RuntimeError('Small SAT guard180s')
        assert sorted(found)==expected
        if 'key'in case:assert nonzero>0
        reports.append(dict(tag=tag,fixture=case,valid_keys=expected,valid_nonzero_first_keys=nonzero,
            variables=schema['variables'],clauses=schema['clauses'],base_clauses=oldschema['clauses'],prefix_unchanged=True))
        print('FIXED WINDOW',tag,'KEYS',len(found),'NONZERO-FIRST',nonzero,flush=True)
    assert total==11280
    paths=[HERE/name for name in ['PLAN.md','fixed_core.py','base_oracle.py','origin_rule.py','encode.py','oracle.py','preflight.py']]
    paths+=list(HERE.glob('tiny*.cnf'))+list(HERE.glob('tiny*_schema.json'))
    (HERE/'preflight.json').write_text(json.dumps(dict(status='PASS',cases=reports,root_permutations_checked=total,
        seconds=time.monotonic()-started,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}),indent=2)+'\n')


if __name__=='__main__':main()
