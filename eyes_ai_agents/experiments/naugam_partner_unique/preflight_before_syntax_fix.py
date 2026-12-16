import itertools,json,time
from pysat.solvers import Solver
from encode import HERE,ROOT,sha,build,write,values,verify_clauses
from oracle import encrypt,literal_decode,physical_model

def main():
    start=time.perf_counter();assert not(HERE/'preflight.json').exists();parent=ROOT/'experiments/naugam_nonce_resync_s8'
    old=json.loads((parent/'preflight.json').read_bytes());assert old['status']=='PASS';fixtures=[dict(r)for r in old['cases']]
    parameter=[7,2,1,3];words=[[6,0],[6,0],[3,2],[3,2]];rows=encrypt(words,list(range(7)),parameter)
    assert rows==[[6,1],[6,1],[3,1],[3,1]];fixtures.append(dict(tag='tiny6',parameter=parameter,rows=rows))
    total=0;records=[];guard=False
    for f in fixtures:
        tag=f['tag'];c,z=build(f['rows'],f['parameter']);write(tag,c,z);expected=[]
        if tag!='tiny6':
            original=json.loads((parent/(tag+'_schema.json')).read_bytes());assert z['variables']==original['variables']and z['uniqueness_base_clauses']==original['clauses']
            with (parent/(tag+'.cnf')).open('rb')as stream:
                next(stream)
                for seq in c.clauses[:original['clauses']]:assert next(stream)==(' '.join(map(str,seq))+' 0\n').encode()
                assert not stream.read()
        for key in itertools.permutations(range(f['parameter'][0])):
            total+=1;decoded=literal_decode(f['rows'],key,f['parameter'])
            if decoded is not None:
                expected.append(list(key));truth=values(z,key,decoded);verify_clauses(c.clauses,truth);physical_model(z,truth)
        if 'valid_keys'in f:assert expected==f['valid_keys']
        found=[]
        with Solver(name='cadical195',bootstrap_with=c.clauses)as solver:
            while solver.solve():
                m={abs(v):v>0 for v in solver.get_model()};truth=bytearray([0]+[m[v]for v in range(1,z['variables']+1)])
                verify_clauses(c.clauses,truth);found.append(physical_model(z,truth)['key']);solver.add_clause([-v if truth[v]else v for bits in z['root']for v in bits])
        assert sorted(found)==expected
        if tag=='tiny6':
            truth=values(z,list(range(7)),words);channels={v['panel']:v for v in z['causal']['channels']};a=dict(channels[0]['tests'])[1];b=dict(channels[1]['tests'])[1]
            assert truth[a]and truth[b]and (-a,-b)not in c.clauses and (-b,-a)not in c.clauses;guard=True
        records.append(dict(tag=tag,parameter=f['parameter'],rows=f['rows'],valid_keys=expected,added_clauses=z['unique_added_clauses']));print(tag,len(expected),'keys',z['unique_added_clauses'],'uniqueness clauses',flush=True)
    assert total==20520 and guard
    sharp_path=ROOT/'experiments/naugam_nonce_prefix_core/result.json';sharp=json.loads(sharp_path.read_bytes())['sharp83'][1]
    c,z=build(sharp['rows'],sharp['parameter']);write('sharp83',c,z);truth=values(z,sharp['key'],sharp['words']);verify_clauses(c.clauses,truth);physical_model(z,truth);(HERE/'sharp83_known.bin').write_bytes(truth)
    files=list(HERE.glob('*.py'))+[HERE/'PLAN.md',parent/'preflight.json',parent/'audit.json',sharp_path,HERE/'sharp83.cnf',HERE/'sharp83_schema.json',HERE/'sharp83_known.bin']]
    files+=list(HERE.glob('tiny*.cnf'))+list(HERE.glob('tiny*_schema.json'))
    result=dict(status='PASS',root_permutations=total,cases=records,duplicate_nonce_guard_exercised=guard,known83_resync_preserved=True,seconds=time.perf_counter()-start,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in files})
    assert result['seconds']<180;(HERE/'preflight.json').write_text(json.dumps(result,indent=2)+'\n');print('PREFLIGHT PASS',result['seconds'],flush=True)
if __name__=='__main__':main()
