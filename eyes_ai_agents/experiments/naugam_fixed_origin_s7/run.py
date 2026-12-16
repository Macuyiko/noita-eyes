import concurrent.futures as cf
import gc,json,shutil,subprocess
import fixed_core
from encode import HERE,ROOT,build,values,write,sha,digest
from oracle import encrypt,physical_model,scan_cnf
from native import IMAGE,BINARY,invoke,sat_check,save


def main():
    assert not(HERE/'result.json').exists(),'Inspect frozen outcome; do not restart'
    assert not subprocess.check_output(['docker','ps','--format','{{.Names}}'],text=True).strip()
    prior=ROOT/'experiments/naugam_eyes_included'
    assert sha(HERE/'fixed_core.py')==sha(prior/'encode.py')
    assert sha(HERE/'base_oracle.py')==sha(prior/'oracle.py')
    assert sha(HERE/'origin_rule.py')==sha(ROOT/'experiments/asynchronous_fresh_origins/run.py')
    foundation=json.loads((prior/'audit.json').read_bytes())
    assert foundation['status']=='PASS'and foundation['cases'][1]['key_equal']
    for path,value in foundation['hashes'].items():assert sha(ROOT/path)==value,path
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for path,value in pre['hashes'].items():assert sha(ROOT/path)==value,path
    coverage_path=ROOT/'experiments/naugam_scan_block03/coverage.json';coverage=json.loads(coverage_path.read_bytes())
    for path,value in coverage['hashes'].items():assert sha(ROOT/path)==value,path
    parameter=dict(d=34,s=7);assert coverage['remaining_order'][0]==parameter
    assert next(r for r in coverage['included_cases']if r['parameter']==parameter)['actual_status']=='UNRUN'
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());actual=[raw['full'][name]for name in raw['names']];assert sum(map(len,actual))==1036
    info=json.loads(subprocess.check_output(['docker','info','--format','{{json .}}'],text=True))
    assert info['NCPU']==24 and info['MemTotal']>=60*2**30;save('docker_info.json',info)
    image=json.loads(subprocess.check_output(['docker','image','inspect',IMAGE],text=True))[0];assert image['Id']==IMAGE;save('image.json',image)
    binary=subprocess.check_output(['docker','run','--rm','--entrypoint','sha256sum',IMAGE,'/opt/painless/build/release/painless_release'],text=True)
    assert binary.split()[0]==BINARY;(HERE/'binary.txt').write_text(binary)
    smallpath=ROOT/'experiments/naugam_flow29/controls.json';small=json.loads(smallpath.read_bytes())[0];assert small['seed']==848000
    save('small_source.json',small)
    sourcepath=ROOT/'experiments/naugam_two_card_tree/sources.json';source=json.loads(sourcepath.read_bytes())[1]
    assert source['seed']==827000 and not source['external'];save('source_original.json',source)
    full=encrypt(source['inputs'],source['key'],(83,34,7,41))
    assert list(map(len,full))==list(map(len,actual))and{x for r in full for x in r}==set(range(83))
    assert not any(a==b for r in full for a,b in zip(r,r[1:]))
    save('control_rows.json',full)
    save('manifest.json',dict(parameter=[83,34,7,41],small_parameter=[29,12,2,14],framing='ordinary_first_included',
        unknown_readset=False,first_input_fixed=False,previous_coverage_sha256=sha(coverage_path),
        previous_order=coverage['remaining_order'],source_seed=827000,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[coverage_path,sourcepath,smallpath,prior/'audit.json',corpus]}))
    inputs=HERE/'inputs';inputs.mkdir(exist_ok=True);schemas={}
    cases=[('small',small['train'],(29,12,2,14),small['key'],[w[:87]for w in small['words']]),
           ('control',full,(83,34,7,41),source['key'],source['inputs']),
           ('actual',actual,(83,34,7,41),None,None)]
    for tag,rows,param,key,words in cases:
        c,schema=build(rows,param);cnf=write(tag,c,schema);old,oldschema=fixed_core.build(rows,param)
        assert c.clauses[:len(old.clauses)]==old.clauses
        assert schema['operations'][:len(oldschema['operations'])]==oldschema['operations']
        for field in ['root','heads','edges','paths','states']:assert schema[field]==oldschema[field]
        save(tag+'_prefix.json',dict(base_variables=oldschema['variables'],base_clauses=oldschema['clauses'],
            operations=len(oldschema['operations']),states=len(oldschema['states']),prefix_unchanged=True))
        del old,oldschema;gc.collect()
        if key is not None:
            truth=values(schema,key,words);certificate=scan_cnf(cnf,truth);physical=physical_model(schema,truth)
            assert physical['key']==key and physical['inputs']==words
            (HERE/(tag+'_known.bin')).write_bytes(truth);save(tag+'_known.json',dict(certificate=certificate,
                states=physical['states_checked'],key_sha256=digest(key),known_sha256=sha(HERE/(tag+'_known.bin'))))
            del truth
        shutil.copyfile(cnf,inputs/(tag+'.cnf'));schemas[tag]=schema
        print('BUILT FIXED',tag,schema['variables'],schema['clauses'],flush=True);del c;gc.collect()
    assert schemas['actual']['paths']==schemas['control']['paths']
    print('ALL KNOWN EXTENSIONS PASS BEFORE ANY NATIVE FIT',flush=True)
    smokes=[]
    for case in [pre['cases'][4],pre['cases'][5],pre['cases'][-2]]:
        tag=case['tag'];shutil.copyfile(HERE/(tag+'.cnf'),inputs/(tag+'.cnf'));rec=invoke(tag,10,30)
        assert rec['status']==('SATISFIABLE'if case['valid_keys']else'UNSATISFIABLE')
        if case['valid_keys']:rec['validation']=sat_check(tag,json.loads((HERE/(tag+'_schema.json')).read_bytes()))
        smokes.append(rec)
    save('native_preflight.json',smokes)
    rec=invoke('small',120,180);rec.update(strict_gate_pass=False,reserve_matches=None,key_equal=False,heads_equal=False)
    if rec['status']=='SATISFIABLE':
        checked=sat_check('small',schemas['small']);rec['validation']=checked;phys=checked['physical']
        prediction=encrypt(small['words'],phys['key'],(29,12,2,14));matches=sum(a==b for row,target in zip(prediction,small['full'])for a,b in zip(row[87:],target[87:]))
        rec.update(key_equal=phys['key']==small['key'],heads_equal=phys['inputs']==[w[:87]for w in small['words']],reserve_matches=matches)
        rec['strict_gate_pass']=rec['key_equal']and rec['heads_equal']and matches==87
    save('small_outcome.json',rec);print('FIXED29 GATE',rec['status'],rec['strict_gate_pass'],flush=True)
    outcomes=[]
    if rec['strict_gate_pass']:
        with cf.ThreadPoolExecutor(max_workers=2)as pool:
            jobs={pool.submit(invoke,kind,600,660):kind for kind in['actual','control']}
            for future in cf.as_completed(jobs):
                kind=jobs[future];native=future.result();native['existence_check_pass']=False
                if native['status']=='SATISFIABLE':
                    native['validation']=sat_check(kind,schemas[kind]);native['existence_check_pass']=True
                    if kind=='control':
                        phys=native['validation']['physical'];native['source_key_equal']=phys['key']==source['key']
                        native['source_head_matches']=sum(a==b for row,word in zip(phys['inputs'],source['inputs'])for a,b in zip(row,word))
                outcomes.append(dict(kind=kind,parameter=parameter,native=native));save('progress.json',outcomes)
                print('FIXED TERMINAL',kind,native['status'],round(native['seconds'],3),flush=True)
    paths=[p for p in HERE.iterdir()if p.is_file()and p.name!='result.json']+[corpus,coverage_path,sourcepath,smallpath,prior/'audit.json']
    save('result.json',dict(image=IMAGE,binary_sha256=BINARY,parameter=[83,34,7,41],framing='ordinary_first_included',
        actual_cells=1036,small_outcome=rec,outcomes=outcomes,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}))
    assert rec['status']!='UNSATISFIABLE'and all(r['native']['status']!='UNSATISFIABLE'for r in outcomes if r['kind']=='control'),'Contradicts known certificate'


if __name__=='__main__':main()
