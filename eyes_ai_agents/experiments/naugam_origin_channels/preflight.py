import itertools as it
import json
import time
from pysat.solvers import Solver
import fresh_basis as baseline
from encode import HERE,ROOT,build,values,write,sha,verify_clauses
from oracle import literal_decode,physical_model


def truth(model,n):
    found={abs(v):v>0 for v in model};assert all(v in found for v in range(1,n+1))
    return bytearray([0]+[found[v]for v in range(1,n+1)])


def prefix_check(c,schema,old,oldschema):
    n=oldschema['variables'];ops=len(oldschema['operations']);m=len(old.clauses)
    assert c.clauses[:m]==old.clauses
    assert schema['operations'][:ops]==oldschema['operations']
    for field in ['root','heads','edges','paths','states','active','base_variables','base_operations','root_matrix']:
        assert schema[field]==oldschema[field],field
    assert schema['origin_base_variables']==n and schema['origin_base_clauses']==m
    assert schema['origin_base_operations']==ops
    return dict(base_variables=n,base_clauses=m,base_states=len(schema['states']),prefix_unchanged=True)


def main():
    start=time.monotonic();previous=ROOT/'experiments/naugam_fresh_channels/preflight.json'
    oldpre=json.loads(previous.read_bytes());assert oldpre['status']=='PASS'
    results=[];total=0
    for case in oldpre['cases']:
        tag=case['tag'];fixture=case['fixture'];rows=fixture['rows'];p=fixture['parameter'][0]
        c,schema=build(rows,fixture['parameter']);old,oldschema=baseline.build(rows,fixture['parameter'])
        unchanged=prefix_check(c,schema,old,oldschema);write(tag,c,schema)
        if 'key'in fixture:
            t=values(schema,fixture['key'],fixture['inputs']);verify_clauses(c.clauses,t);physical_model(schema,t)
            (HERE/(tag+'_known.bin')).write_bytes(t)
        expected=[];anchor=rows[0][0];checked=0
        for tail in it.permutations([x for x in range(p)if x!=anchor]):
            key=[anchor,*tail];checked+=1;total+=1
            if literal_decode(rows,key,fixture['parameter'])is not None:expected.append(key)
            if time.monotonic()-start>180:raise RuntimeError('Small guard180s')
        actual=[]
        with Solver(name='cadical195',bootstrap_with=c.clauses)as solver:
            while solver.solve():
                t=truth(solver.get_model(),schema['variables']);verify_clauses(c.clauses,t)
                physical=physical_model(schema,t);actual.append(physical['key']);assert physical['key']in expected
                solver.add_clause([-v if t[v]else v for bits in schema['root']for v in bits])
                if time.monotonic()-start>180:raise RuntimeError('Small SAT guard180s')
        assert sorted(actual)==expected==case['valid_keys']
        results.append(dict(tag=tag,fixture=fixture,valid_keys=expected,root_permutations_checked=checked,
            variables=schema['variables'],clauses=schema['clauses'],unchanged=unchanged))
        print('EXACT ROOT CHANNEL',tag,len(expected),'keys',flush=True)
    assert total==41280
    assert any(t!=u for case in results for a,b,t,u in json.loads((HERE/(case['tag']+'_schema.json')).read_bytes())['origin_added_coordinates'])
    paths=[HERE/name for name in ['PLAN.md','core.py','core_oracle.py','baseline.py','base_oracle.py','root_basis.py','fresh_rule.py','fresh_basis.py','origin_rule.py','encode.py','oracle.py','preflight.py']]+[previous]
    paths+=list(HERE.glob('tiny*.cnf'))+list(HERE.glob('tiny*_schema.json'))
    (HERE/'preflight.json').write_text(json.dumps(dict(status='PASS',cases=results,root_permutations_checked=total,
        seconds=time.monotonic()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}),indent=2)+'\n')


if __name__=='__main__':main()
