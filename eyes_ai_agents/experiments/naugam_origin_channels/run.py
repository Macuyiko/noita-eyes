import gc
import json
import shutil
import subprocess
import fresh_basis as baseline
from encode import HERE,ROOT,build,values,write,sha,digest
from oracle import scan_cnf,physical_model,encrypt
from native import IMAGE,BINARY,invoke,sat_check,save


def main():
    assert not(HERE/'result.json').exists(),'Inspect frozen outcomes; do not restart'
    assert not subprocess.check_output(['docker','ps','--format','{{.Names}}'],text=True).strip()
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());assert sum(len(raw['full'][n])for n in raw['names'])==1036
    old=ROOT/'experiments/naugam_fresh_channels'
    for name in ['core.py','core_oracle.py','baseline.py','base_oracle.py','oracle.py','root_basis.py','fresh_rule.py']:assert sha(HERE/name)==sha(old/name)
    assert sha(HERE/'fresh_basis.py')==sha(old/'encode.py')
    assert sha(HERE/'origin_rule.py')==sha(ROOT/'experiments/asynchronous_fresh_origins/run.py')
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for path,value in pre['hashes'].items():assert sha(ROOT/path)==value,path
    image=json.loads(subprocess.check_output(['docker','image','inspect',IMAGE],text=True))[0]
    assert image['Id']==IMAGE;save('image.json',image)
    binary=subprocess.check_output(['docker','run','--rm','--entrypoint','sha256sum',IMAGE,'/opt/painless/build/release/painless_release'],text=True)
    assert binary.split()[0]==BINARY;(HERE/'binary.txt').write_text(binary)
    inputs=HERE/'inputs';inputs.mkdir(exist_ok=True);sources={};schemas={}
    original_files=[ROOT/'experiments/naugam_unknown_readset/control_source.json',
        ROOT/'experiments/naugam_unknown_readset83/control_source.json']
    for tag,path in zip(['source29','source83'],original_files):
        local=HERE/(tag+'_source.json');local.write_bytes(path.read_bytes());src=json.loads(path.read_bytes());sources[tag]=src
        training=[w[:len(r)]for w,r in zip(src['words'],src['train'])]
        c,schema=build(src['train'],src['parameter']);cnf=write(tag,c,schema)
        previous,prior=baseline.build(src['train'],src['parameter'])
        assert c.clauses[:len(previous.clauses)]==previous.clauses
        assert schema['operations'][:len(prior['operations'])]==prior['operations']
        for field in ['root','heads','edges','paths','states','active']:
            assert schema[field]==prior[field],field
        assert schema['origin_base_variables']==prior['variables']
        save(tag+'_prefix.json',dict(base_variables=prior['variables'],base_clauses=prior['clauses'],
            operations=len(prior['operations']),states=len(prior['states']),prefix_unchanged=True))
        del previous,prior;gc.collect()
        t=values(schema,src['key'],training);certificate=scan_cnf(cnf,t);physical=physical_model(schema,t)
        assert physical['key']==src['key']and physical['inputs']==training
        assert encrypt(src['words'],src['key'],(*src['parameter'],src['parameter'][0]))==src['full']
        (HERE/(tag+'_known.bin')).write_bytes(t)
        save(tag+'_known.json',dict(certificate=certificate,states=physical['states_checked'],
            source_sha256=sha(path),known_sha256=sha(HERE/(tag+'_known.bin'))))
        shutil.copyfile(cnf,inputs/(tag+'.cnf'));schemas[tag]=schema
        print('KNOWN PASS',tag,schema['variables'],schema['clauses'],flush=True);del c,t;gc.collect()
    smokes=[]
    for case in [pre['cases'][4],pre['cases'][5],pre['cases'][-1]]:
        tag=case['tag'];shutil.copyfile(HERE/(tag+'.cnf'),inputs/(tag+'.cnf'));rec=invoke(tag,10,30)
        assert rec['status']==('SATISFIABLE'if case['valid_keys']else'UNSATISFIABLE')
        if case['valid_keys']:rec['validation']=sat_check(tag,json.loads((HERE/(tag+'_schema.json')).read_bytes()))
        smokes.append(rec)
    save('native_preflight.json',smokes);print('NATIVE TINY PASS',flush=True)
    outcomes=[]
    for tag,seconds,outer,reserve_total in [('source29',120,180,87),('source83',600,660,207)]:
        src=sources[tag];schema=schemas[tag];rec=invoke(tag,seconds,outer)
        rec.update(key_equal=False,training_heads_equal=False,reserve_matches=None,recovery_gate_pass=False)
        training=[w[:len(r)]for w,r in zip(src['words'],src['train'])]
        if rec['status']=='SATISFIABLE':
            validation=sat_check(tag,schema);rec['validation']=validation;physical=validation['physical']
            rec['key_equal']=physical['key']==src['key'];rec['training_heads_equal']=physical['inputs']==training
            prediction=encrypt(src['words'],physical['key'],schema['parameter'])
            rec['reserve_matches']=sum(a==b for row,target,train in zip(prediction,src['full'],src['train'])
                for a,b in zip(row[len(train):],target[len(train):]))
            rec['recovery_gate_pass']=rec['key_equal']and rec['training_heads_equal']and rec['reserve_matches']==reserve_total
        assert rec['status']!='UNSATISFIABLE','Contradicts known exact physical extension'
        outcomes.append(rec);save('progress.json',outcomes)
        print('GATE',tag,rec['status'],rec['recovery_gate_pass'],rec['reserve_matches'],flush=True)
        if not rec['recovery_gate_pass']:break
    paths=[p for p in HERE.iterdir()if p.is_file()and p.name!='result.json']+[corpus,*original_files]
    save('result.json',dict(image=IMAGE,binary_sha256=BINARY,outcomes=outcomes,actual_fit=False,actual_cells_loaded=1036,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}))


if __name__=='__main__':main()
