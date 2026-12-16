import itertools,json,time
from pysat.solvers import Solver
from encode import HERE,ROOT,sha,build,write,values,verify_clauses
from oracle import encrypt,literal_decode,physical_model

def main():
    start=time.perf_counter();assert not(HERE/'preflight.json').exists();oldpath=ROOT/'experiments/naugam_full_nonce/preflight.json';old=json.loads(oldpath.read_bytes());assert old['status']=='PASS'
    fixtures=[dict(tag=c['tag'],parameter=c['parameter'],rows=c['rows'],old_valid_keys=c['valid_keys'])for c in old['cases']]
    for tag,param,words in [('tiny3',[5,1,1,2],[[0,0,0],[1,0,0]]),('tiny4',[7,2,1,3],[[6,0,2],[3,2,2]]),('tiny5',[7,5,5,3],[[4,0],[0,2]])]:
        key=list(range(param[0]));fixtures.append(dict(tag=tag,parameter=param,rows=encrypt(words,key,param),key=key,words=words))
    records=[];total=0
    for f in fixtures:
        tag=f['tag'];c,z=build(f['rows'],f['parameter']);write(tag,c,z);expected=[]
        for key in itertools.permutations(range(f['parameter'][0])):
            total+=1;words=literal_decode(f['rows'],key,f['parameter'])
            if words is not None:
                expected.append(list(key));t=values(z,key,words);verify_clauses(c.clauses,t);physical_model(z,t)
        if 'old_valid_keys'in f:assert expected==f['old_valid_keys']
        found=[]
        with Solver(name='cadical195',bootstrap_with=c.clauses)as solver:
            while solver.solve():
                m={abs(v):v>0 for v in solver.get_model()};t=bytearray([0]+[m[v]for v in range(1,z['variables']+1)])
                verify_clauses(c.clauses,t);found.append(physical_model(z,t)['key']);solver.add_clause([-v if t[v]else v for bits in z['root']for v in bits])
        assert sorted(found)==expected
        records.append(dict(tag=tag,parameter=f['parameter'],rows=f['rows'],valid_keys=expected,causal_clauses=z['causal_added_clauses']))
        print('TINY',tag,len(expected),'keys',z['causal_added_clauses'],'causal clauses',flush=True)
    assert total==15480 and len(records[0]['valid_keys'])==48 and not records[1]['valid_keys']
    oldresult=ROOT/'experiments/naugam_nonce_prefix_core/result.json';sharp=json.loads(oldresult.read_bytes())['sharp83'][1]
    c,z=build(sharp['rows'],sharp['parameter']);write('sharp83',c,z);t=values(z,sharp['key'],sharp['words']);verify_clauses(c.clauses,t);physical_model(z,t);(HERE/'sharp83_known.bin').write_bytes(t)
    paths=list(HERE.glob('*.py'))+[HERE/'PLAN.md',HERE/'proof.json',oldpath,oldresult,HERE/'sharp83.cnf',HERE/'sharp83_schema.json',HERE/'sharp83_known.bin']
    paths+=list(HERE.glob('tiny*.cnf'))+list(HERE.glob('tiny*_schema.json'))
    result=dict(status='PASS',root_permutations=total,cases=records,known83_resync_preserved=True,seconds=time.perf_counter()-start,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    assert result['seconds']<180;(HERE/'preflight.json').write_text(json.dumps(result,indent=2)+'\n');print('PREFLIGHT PASS',result['seconds'],flush=True)
if __name__=='__main__':main()
