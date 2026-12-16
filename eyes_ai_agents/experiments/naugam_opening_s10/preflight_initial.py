import collections,itertools,json,random,time
from pysat.solvers import Solver
import fixed_core
from encode import HERE,ROOT,build,values,write,sha,verify_clauses,majority
from oracle import encrypt,literal_decode,physical_model

def truth(model,n):
    found={abs(v):v>0 for v in model};assert all(i in found for i in range(1,n+1))
    return bytearray([0]+[found[i]for i in range(1,n+1)])

def main():
    assert not(HERE/'preflight.json').exists();start=time.perf_counter();reports=[];total=0
    previous=json.loads((ROOT/'experiments/naugam_fixed_origin_s7/preflight.json').read_bytes())
    fixtures=[r['fixture']for r in previous['cases']];rng=random.Random(887007)
    for param,prefix in [([7,2,1,3],[[0,0,0],[1,0,0],[2,0,0]]),([7,6,4,3],[[0,0,1],[1,0,0],[2,0,0]])]:
        words=[w+[rng.randrange(3)for _ in range(9)]for w in prefix];key=list(range(7))
        rows=encrypt(words,key,param);assert len(set(r[1]for r in rows))==len(set(r[2]for r in rows))==1
        assert rows[0][2]not in {r[0]for r in rows}|{rows[0][1]}
        fixtures.append(dict(parameter=param,key=key,words=words,rows=rows))
    for i,case in enumerate(fixtures):
        tag='tiny'+str(i);c,z=build(case['rows'],case['parameter']);old,oz=fixed_core.build(case['rows'],case['parameter'])
        assert c.clauses[:len(old.clauses)]==old.clauses
        for field in ['root','heads','edges','paths','states']:assert z[field]==oz[field]
        assert z['operations'][:len(oz['operations'])]==oz['operations']
        write(tag,c,z)
        if 'key'in case:
            t=values(z,case['key'],case['words']);verify_clauses(c.clauses,t);physical_model(z,t)
            (HERE/(tag+'_known.bin')).write_bytes(t)
        expected=[]
        for key in itertools.permutations(range(case['parameter'][0])):
            total+=1
            if literal_decode(case['rows'],key,case['parameter'])is not None:expected.append(list(key))
        found=[]
        with Solver(name='cadical195',bootstrap_with=c.clauses)as solver:
            while solver.solve():
                t=truth(solver.get_model(),z['variables']);verify_clauses(c.clauses,t);found.append(physical_model(z,t)['key'])
                solver.add_clause([-v if t[v]else v for bits in z['root']for v in bits])
        assert sorted(found)==expected
        reports.append(dict(tag=tag,fixture=case,valid_keys=expected,variables=z['variables'],clauses=z['clauses'],
            base_variables=z['base_variables'],base_clauses=z['base_clauses'],groups=z['opening_groups'],majorities=len(z['majority_channels'])))
        print('TINY',tag,'keys',len(found),'groups',len(z['opening_groups']),'majority',len(z['majority_channels']),flush=True)
    assert total==21360
    circuit=fixed_core.Circuit();heads=[[circuit.var()for _ in range(3)]for _ in range(3)]
    for row in heads:circuit.exactly_one(row)
    majority(circuit,heads,7,6);abstract=[]
    with Solver(name='cadical195',bootstrap_with=circuit.clauses)as solver:
        for hs in itertools.product(range(3),repeat=3):
            expected=any(sum(h!=main for h in hs)<=1 and all(h==main or(main-h)%7 in {6,5}for h in hs)for main in range(3))
            sat=solver.solve(assumptions=[heads[i][h]for i,h in enumerate(hs)]);assert sat==expected
            abstract.append(dict(heads=hs,satisfiable=sat))
    # Physical27-cell fixtures retain every possible outlier, not their failing tails.
    witnesspath=ROOT/'experiments/naugam_third_head_bound/opening_witnesses.json'
    witnesses=json.loads(witnesspath.read_bytes())['witnesses'];prefixes=[]
    for rec in witnesses:
        param=rec['parameter'];key=rec['key'];words=[w[:3]for w in rec['inputs']]
        rows=encrypt(words,key,param);c,z=build(rows,param);t=values(z,key,words);verify_clauses(c.clauses,t);physical_model(z,t)
        prefixes.append(dict(tag=rec['tag'],cells=sum(map(len,rows)),clauses=len(c.clauses),key_hash=fixed_core.digest(key)))
    assert len(prefixes)==10
    paths=[HERE/name for name in ['PLAN.md','fixed_core.py','base_oracle.py','encode.py','oracle.py','preflight.py']]
    paths+=list(HERE.glob('tiny*.cnf'))+list(HERE.glob('tiny*_schema.json'))+[witnesspath]
    (HERE/'preflight.json').write_text(json.dumps(dict(status='PASS',cases=reports,root_permutations=total,abstract_majority=abstract,
        prefix_witnesses=prefixes,seconds=time.perf_counter()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}),indent=2)+'\n')
if __name__=='__main__':main()
