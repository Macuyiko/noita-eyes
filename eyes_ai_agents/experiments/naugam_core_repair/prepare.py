import gc,itertools,json,random,sys
from pathlib import Path
import pycryptosat,ortools
from bare_core import HERE,ROOT,build,values,verify_clauses,write,sha,decode_model
from bare_oracle import encrypt,literal_decode,physical_model,scan_cnf
from engine import guarded,search,save
PREV=HERE.parent/'naugam_frequency_tempering';PARAM=[83,33,8,41]

def main():
    assert not(HERE/'preflight.json').exists()
    assert pycryptosat.__version__=='5.18.0'and ortools.__version__=='9.15.6755'
    tiny=[]
    for case in range(8):
        rng=random.Random(915000+case);key=rng.sample(range(5),5);pred=rng.sample(range(5),5);param=[5,2,1,2]
        words=[[rng.randrange(5)]+[rng.randrange(2)for _ in range(11)]for _ in range(2)];rows=encrypt(words,key,param)
        valid=[list(k)for k in itertools.permutations(range(5))if literal_decode(rows,list(k),param)is not None]
        optimum=min(sum(x!=y for x,y in zip(k,pred))for k in valid)
        c,z=build(rows,param);guards=guarded(c,z,pred)
        # Check exact SAT projection for every root, not only optimization outcome.
        sat=pycryptosat.Solver(threads=1);sat.add_clauses(c.clauses)
        for k in itertools.permutations(range(5)):
            assumptions=[v if k[q]>>bit&1 else-v for q,bits in enumerate(z['root'])for bit,v in enumerate(bits)]
            answer,_=sat.solve(assumptions);assert answer==(list(k)in valid)
        def oracle(core):
            assert all(any(k[q]!=pred[q]for q in core)for k in valid)
        out,assignment=search(c.clauses,z,HERE/f'tiny{case}',threads=1,budget=30,verbose=0,core_oracle=oracle)
        assert out['status']=='SAT';verify_clauses(c.clauses,assignment);returned=physical_model(z,assignment)
        distance=sum(x!=y for x,y in zip(returned['key'],pred));assert distance==optimum
        tiny.append(dict(case=case,valid_roots=len(valid),minimum_distance=optimum,returned_distance=distance,cores=len(out['cores'])))
    reports=[]
    for i in range(2):
        src=json.loads((PREV/f'source{i}.json').read_bytes());pred=json.loads((PREV/f'control{i}.json').read_bytes())['selected']['key']
        c,z=build(src['rows'],PARAM);guards=guarded(c,z,pred);assignment=values(z,src['key'],src['words'])
        for q,g in enumerate(guards):assignment[g]=src['key'][q]==pred[q]
        checked=verify_clauses(c.clauses,assignment);physical=physical_model(z,assignment)
        assert physical['key']==src['key']and physical['inputs']==src['words']
        path=write(f'control{i}',c,z);(HERE/f'control{i}_known.bin').write_bytes(assignment)
        independent=scan_cnf(path,assignment);assert independent['clauses_checked']==checked
        reports.append(dict(case=i,variables=c.n,clauses=checked,cnf_sha256=sha(path),source_sha256=sha(PREV/f'source{i}.json'),
                            predicted_sha256=sha(PREV/f'control{i}.json'),truth_states=physical['states_checked'],known_sha256=sha(HERE/f'control{i}_known.bin')))
        print('PREPARED',i,c.n,checked,flush=True);del c,z,assignment;gc.collect()
    assert sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());assert sum(len(raw['full'][n])for n in raw['names'])==1036
    files=list(HERE.glob('*.py'))+[HERE/'PLAN.md',ROOT/'data/corpus.json']+[HERE/f'control{i}{suffix}'for i in range(2)for suffix in ['.cnf','_schema.json','_known.bin']]+[PREV/f'{kind}{i}.json'for i in range(2)for kind in ['source','control']]
    save(HERE/'preflight.json',dict(status='PASS',tiny=tiny,full=reports,hashes={str(p.relative_to(ROOT)):sha(p)for p in files},
        pycryptosat_version=pycryptosat.__version__,native_module=str(pycryptosat.__file__),native_module_sha256=sha(Path(pycryptosat.__file__)),ortools_version=ortools.__version__))
    print('PREFLIGHT PASS')
if __name__=='__main__':main()
