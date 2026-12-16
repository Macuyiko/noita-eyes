import itertools,json,time
from pysat.solvers import Solver
from encode import HERE,ROOT,sha,build,values,write,verify_clauses
from oracle import encrypt,literal_decode,physical_model

def main():
    start=time.perf_counter();assert not(HERE/'preflight.json').exists();parent=ROOT/'experiments/naugam_window37'
    earlier=ROOT/'experiments/naugam_maximal_core';a=json.loads((earlier/'preflight.json').read_bytes());b=json.loads((parent/'preflight.json').read_bytes())
    fixtures=[(r['tag'],r['fixture'],r['valid_keys'],earlier)for r in a['cases']]
    fixtures +=[(r['tag'],dict(parameter=r['parameter'],rows=r['rows']),r['valid_keys'],parent)for r in b['cases']]
    records=[];total=0
    for tag,fixture,oldkeys,folder in fixtures:
        c,z=build(fixture['rows'],fixture['parameter']);write(tag,c,z)
        old=json.loads((folder/(tag+'_schema.json')).read_bytes());assert sha(folder/(tag+'.cnf'))==old['cnf_sha256']
        for field,value in old.items():
            if field not in ['clauses','cnf_sha256']:assert json.loads(json.dumps(z[field]))==value,field
        assert z['horizon_base_clauses']==old['clauses']
        with (folder/(tag+'.cnf')).open('rb')as stream:
            next(stream)
            for clause in c.clauses[:old['clauses']]:assert next(stream)==(' '.join(map(str,clause))+' 0\n').encode()
            assert not stream.read()
        expected=[]
        for key in itertools.permutations(range(fixture['parameter'][0])):
            total+=1;words=literal_decode(fixture['rows'],key,fixture['parameter'])
            if words is not None:
                expected.append(list(key));truth=values(z,key,words);verify_clauses(c.clauses,truth);physical_model(z,truth)
        assert expected==oldkeys;found=[]
        with Solver(name='cadical195',bootstrap_with=c.clauses)as solver:
            while solver.solve():
                model={abs(v):v>0 for v in solver.get_model()};truth=bytearray([0]+[model[v]for v in range(1,z['variables']+1)])
                verify_clauses(c.clauses,truth);found.append(physical_model(z,truth)['key']);solver.add_clause([-v if truth[v]else v for bits in z['root']for v in bits])
        assert sorted(found)==expected
        records.append(dict(tag=tag,fixture=fixture,valid_keys=expected,horizon_clauses=z['horizon_added_clauses'],old_folder=str(folder.relative_to(ROOT))))
        print(tag,len(expected),'keys',z['horizon_added_clauses'],'horizon clauses',flush=True)
    assert total==757200
    path=ROOT/'experiments/naugam_third_head_bound/opening_witnesses.json';outliers=0
    for rec in json.loads(path.read_bytes())['witnesses']:
        words=[w[:3]for w in rec['words']];rows=encrypt(words,rec['key'],rec['parameter']);c,z=build(rows,rec['parameter'])
        assert z['horizon_rules']['limit']==1
        truth=values(z,rec['key'],words);verify_clauses(c.clauses,truth);physical_model(z,truth);outliers+=len({w[2]for w in words})>1
    assert outliers==9
    proof=ROOT/'experiments/naugam_opening_horizon';audit=json.loads((proof/'audit.json').read_bytes());assert audit['status']=='PASS'
    for p,v in audit['hashes'].items():assert sha(ROOT/p)==v,p
    paths=list(HERE.glob('*.py'))+[HERE/'PLAN.md',earlier/'preflight.json',parent/'preflight.json',proof/'audit.json',proof/'THEOREM.md',path]
    paths+=list(HERE.glob('tiny*.cnf'))+list(HERE.glob('tiny*_schema.json'))
    pre=dict(status='PASS',root_permutations=total,cases=records,old83_openings=10,old83_outliers_preserved=9,seconds=time.perf_counter()-start,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    assert pre['seconds']<180;(HERE/'preflight.json').write_text(json.dumps(pre,indent=2)+'\n');print('PREFLIGHT PASS',pre['seconds'],flush=True)
if __name__=='__main__':main()
