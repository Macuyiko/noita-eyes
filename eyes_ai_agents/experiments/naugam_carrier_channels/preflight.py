import itertools,json,math,time
from pysat.solvers import Solver
import prior_core
from encode import HERE,ROOT,build,values,write,sha,verify_clauses
from oracle import encrypt,literal_decode,physical_model

def main():
    assert not(HERE/'preflight.json').exists();start=time.perf_counter()
    old=json.loads((ROOT/'experiments/naugam_fixed_origin_s7/preflight.json').read_bytes())
    fixtures=[r['fixture']for r in old['cases']if math.gcd(r['fixture']['parameter'][1],r['fixture']['parameter'][0])==1]
    for param,key,words in [([7,2,0,3],[2,5,1,4,0,6,3],[[2,0,1,2,1,0],[1,0,2,1,0,2]]),
                            ([5,1,0,5],list(range(5)),[[0,0,2,2,4]])]:
        fixtures.append(dict(parameter=param,key=key,words=words,rows=encrypt(words,key,param)))
    assert fixtures[-1]['rows']==[[0,1,2,3,4]]
    reports=[];total=0
    for i,case in enumerate(fixtures):
        tag='tiny'+str(i);param=case['parameter'];c,z=build(case['rows'],param);before,bz=prior_core.build(case['rows'],param)
        assert c.clauses[:len(before.clauses)]==before.clauses
        for field in ['root','heads','states','edges','paths','operations']:assert z[field]==bz[field]
        write(tag,c,z)
        if 'key'in case:
            truth=values(z,case['key'],case['words']);verify_clauses(c.clauses,truth);physical_model(z,truth)
            (HERE/(tag+'_known.bin')).write_bytes(truth)
        expected=[]
        for key in itertools.permutations(range(param[0])):
            total+=1
            if literal_decode(case['rows'],key,param)is not None:expected.append(list(key))
        found=[]
        with Solver(name='cadical195',bootstrap_with=c.clauses)as solver:
            while solver.solve():
                model=solver.get_model();truth=bytearray(z['variables']+1)
                assert {abs(v)for v in model}>=set(range(1,z['variables']+1))
                for v in model:truth[abs(v)]=v>0
                verify_clauses(c.clauses,truth);found.append(physical_model(z,truth)['key'])
                solver.add_clause([-v if truth[v]else v for bits in z['root']for v in bits])
        assert sorted(found)==expected
        assert time.perf_counter()-start<180
        reports.append(dict(tag=tag,fixture=case,valid_keys=expected,variables=z['variables'],clauses=z['clauses'],
                            prior_clauses=bz['clauses'],carriers=len(z['carriers']),queries=len(z['carrier_queries'])))
        print('TINY',tag,'keys',len(found),'carriers',len(z['carriers']),flush=True)
    assert total==16200
    paths=[HERE/name for name in ['PLAN.md','fixed_core.py','base_oracle.py','origin_rule.py','prior_core.py','prior_oracle.py','encode.py','oracle.py','preflight.py']]
    paths+=list(HERE.glob('tiny*.cnf'))+list(HERE.glob('tiny*_schema.json'))
    (HERE/'preflight.json').write_text(json.dumps(dict(status='PASS',cases=reports,root_permutations=total,
        seconds=time.perf_counter()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}),indent=2)+'\n')
if __name__=='__main__':main()
