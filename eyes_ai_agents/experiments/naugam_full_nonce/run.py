import concurrent.futures as cf
import gc
import json
import shutil
import subprocess
from encode import HERE,ROOT,build,values,write,sha,digest
from oracle import encrypt,physical_model,scan_cnf
from native import IMAGE,BINARY,invoke,sat_check,save

def main():
    pending=subprocess.check_output(['docker','ps','--filter','name=eyes-scan-n868-','--format','{{.Names}}'],text=True)
    assert not pending.strip(),'Wait for the ORIGINAL N868 handles; do not overlap or restart them'
    previous=json.loads((ROOT/'experiments/naugam_scan_block03/result.json').read_bytes())
    assert len(previous['outcomes'])==4 and not any(r['kind']=='actual'and r['native']['status']=='SATISFIABLE'for r in previous['outcomes'])
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for path,value in pre['hashes'].items():assert sha(ROOT/path)==value,path
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());actual=[raw['full'][n]for n in raw['names']];assert sum(map(len,actual))==1036
    sourcepath=ROOT/'experiments/naugam_two_card_tree/sources.json';original=json.loads(sourcepath.read_bytes())[1]
    words=[word[:]for word in original['inputs']]
    for i,word in enumerate(words):word[0]=41+i
    source=dict(original_seed=original['seed'],key=original['key'],inputs=words,rows=encrypt(words,original['key'],(83,33,8,41)),first_input_domain=83,body_input_domain=41)
    assert [w[1:]for w in words]==[w[1:]for w in original['inputs']]
    assert [w[0]for w in words]==list(range(41,50))
    assert set(c for row in source['rows']for c in row)==set(range(83))
    assert list(map(len,source['rows']))==list(map(len,actual))
    assert not any(a==b for row in source['rows']for a,b in zip(row[1:],row[2:]))
    save('control_source.json',source);inputs=HERE/'inputs';inputs.mkdir(exist_ok=True);smoke=[]
    paths=[]
    for tag,rows in [('actual',actual),('control',source['rows'])]:
        c,schema=build(rows,(83,33,8,41));cnf=write(tag,c,schema);paths.append(schema['paths'])
        if tag=='control':
            truth=values(schema,source['key'],words);certificate=scan_cnf(cnf,truth);physical=physical_model(schema,truth)
            assert physical['key']==source['key']and physical['inputs']==words
            (HERE/'control_known.bin').write_bytes(truth);save('control_known.json',dict(certificate=certificate,states=physical['states_checked'],key_sha256=digest(source['key'])))
        shutil.copyfile(cnf,inputs/(tag+'.cnf'));print('BUILT',tag,schema['variables'],schema['clauses'],flush=True);del c,schema;gc.collect()
    assert paths[0]==paths[1];print('FULL NONCE SOURCE CERTIFICATE PASS',flush=True)
    for case in pre['cases']:
        tag=case['tag'];shutil.copyfile(HERE/(tag+'.cnf'),inputs/(tag+'.cnf'));native=invoke(tag,10,30)
        assert native['status']==('SATISFIABLE'if case['valid_keys']else'UNSATISFIABLE')
        if case['valid_keys']:native['validation']=sat_check(tag,json.loads((HERE/(tag+'_schema.json')).read_bytes()))
        smoke.append(native)
    save('native_preflight.json',smoke);print('NATIVE NONCE TINY PASS',flush=True)
    outcomes=[]
    with cf.ThreadPoolExecutor(max_workers=2)as pool:
        jobs={pool.submit(invoke,tag,600,660):tag for tag in ('actual','control')}
        for future in cf.as_completed(jobs):
            tag=jobs[future];native=future.result()
            if native['status']=='SATISFIABLE':
                schema=json.loads((HERE/(tag+'_schema.json')).read_bytes());native['validation']=sat_check(tag,schema)
                if tag=='control':
                    physical=native['validation']['physical'];native['key_equal']=physical['key']==source['key'];native['input_matches']=sum(a==b for w,v in zip(physical['inputs'],words)for a,b in zip(w,v))
            outcomes.append(native);save('progress.json',outcomes);print('NONCE TERMINAL',tag,native['status'],round(native['seconds'],3),flush=True)
    assert all(r['status']!='UNSATISFIABLE'for r in outcomes if r['tag']=='control'),'Contradicts known full nonce certificate'
    paths=[p for p in HERE.iterdir()if p.is_file()and p.name!='result.json']+[corpus,sourcepath]
    save('result.json',dict(image=IMAGE,binary_sha256=BINARY,parameter=[83,33,8,41],initial_input_domain=83,body_input_domain=41,actual_cells=1036,outcomes=outcomes,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}))

if __name__=='__main__':main()
