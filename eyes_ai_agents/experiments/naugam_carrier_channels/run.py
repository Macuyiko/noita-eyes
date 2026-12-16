import gc,json,shutil,subprocess
import prior_core
from encode import HERE,ROOT,build,values,write,sha,digest
from oracle import encrypt,physical_model,scan_cnf
from native import IMAGE,BINARY,invoke,sat_check,save

def main():
    assert not(HERE/'result.json').exists(),'do not restart a frozen experiment'
    assert not subprocess.check_output(['docker','ps','--format','{{.Names}}'],text=True).strip()
    old=ROOT/'experiments/naugam_fixed_origin_s7'
    copies={'fixed_core.py':'fixed_core.py','base_oracle.py':'base_oracle.py','origin_rule.py':'origin_rule.py','prior_core.py':'encode.py','prior_oracle.py':'oracle.py'}
    for a,b in copies.items():assert sha(HERE/a)==sha(old/b)
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for path,value in pre['hashes'].items():assert sha(ROOT/path)==value
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());assert sum(len(raw['full'][n])for n in raw['names'])==1036
    image=json.loads(subprocess.check_output(['docker','image','inspect',IMAGE],text=True))[0];assert image['Id']==IMAGE;save('image.json',image)
    binary=subprocess.check_output(['docker','run','--rm','--entrypoint','sha256sum',IMAGE,'/opt/painless/build/release/painless_release'],text=True)
    assert binary.split()[0]==BINARY;save('binary.json',dict(sha256=BINARY))
    smallpath=ROOT/'experiments/naugam_flow29/controls.json';small=json.loads(smallpath.read_bytes())[0];assert small['seed']==848000
    sourcepath=ROOT/'experiments/naugam_two_card_tree/sources.json';source=json.loads(sourcepath.read_bytes())[1];assert source['seed']==827000
    controlpath=old/'control_rows.json';full=json.loads(controlpath.read_bytes())
    assert encrypt(source['inputs'],source['key'],[83,34,7,41])==full
    save('small_source.json',small);save('source_original.json',source);save('control_rows.json',full)
    save('manifest.json',dict(copies=copies,hashes={str(p.relative_to(ROOT)):sha(p)for p in[smallpath,sourcepath,controlpath,corpus]},
        source_key_sha256=digest(source['key']),source_inputs_sha256=digest(source['inputs']),
        actual_fit=False,unknown_readset=False,first_input_gauge=False,full_parameter=[83,34,7,41]))
    inputs=HERE/'inputs';inputs.mkdir(exist_ok=True);schemas={}
    for tag,rows,param,key,words in [('small',small['train'],[29,12,2,14],small['key'],[w[:87]for w in small['words']]),
                                    ('control',full,[83,34,7,41],source['key'],source['inputs'])]:
        c,z=build(rows,param);before,bz=prior_core.build(rows,param)
        assert c.clauses[:len(before.clauses)]==before.clauses
        for field in ['root','heads','states','edges','paths','operations']:assert z[field]==bz[field]
        save(tag+'_prefix.json',dict(prior_variables=bz['variables'],prior_clauses=bz['clauses'],
             prefix_unchanged=True,carriers=len(z['carriers']),queries=len(z['carrier_queries'])))
        del before,bz;gc.collect();cnf=write(tag,c,z)
        truth=values(z,key,words);cert=scan_cnf(cnf,truth);physical=physical_model(z,truth)
        assert physical['key']==key and physical['inputs']==words
        (HERE/(tag+'_known.bin')).write_bytes(truth);save(tag+'_known.json',dict(certificate=cert,states=physical['states_checked'],key_sha256=digest(key)))
        shutil.copyfile(cnf,inputs/(tag+'.cnf'));schemas[tag]=z
        print('BUILT',tag,z['variables'],z['clauses'],'carriers',len(z['carriers']),flush=True)
        del c,truth;gc.collect()
    print('ALL KNOWN CLAUSES AND PHYSICAL STATES PASS BEFORE FIT',flush=True)
    smokes=[]
    for tag in ['tiny0','tiny1','tiny2']:
        shutil.copyfile(HERE/(tag+'.cnf'),inputs/(tag+'.cnf'));rec=invoke(tag,10,30)
        case=next(r for r in pre['cases']if r['tag']==tag)
        assert rec['status']==('SATISFIABLE'if case['valid_keys']else'UNSATISFIABLE')
        if case['valid_keys']:rec['validation']=sat_check(tag,json.loads((HERE/(tag+'_schema.json')).read_bytes()))
        smokes.append(rec)
    save('native_preflight.json',smokes)
    outcomes=[]
    for tag,limit,guard in [('small',120,180),('control',600,660)]:
        rec=invoke(tag,limit,guard);rec.update(strict_gate_pass=False,key_equal=False,heads_equal=False)
        if rec['status']=='SATISFIABLE':
            checked=sat_check(tag,schemas[tag]);rec['validation']=checked;physical=checked['physical']
            key=small['key']if tag=='small'else source['key'];words=[w[:87]for w in small['words']]if tag=='small'else source['inputs']
            rec.update(key_equal=physical['key']==key,heads_equal=physical['inputs']==words)
            rec['strict_gate_pass']=rec['key_equal']and rec['heads_equal']
            if tag=='small':
                predicted=encrypt(small['words'],physical['key'],[29,12,2,14]);matches=sum(a==b for row,target in zip(predicted,small['full'])for a,b in zip(row[87:],target[87:]))
                rec['reserve_matches']=matches;rec['strict_gate_pass']&=matches==87
        save(tag+'_outcome.json',rec);outcomes.append(rec);print('OUTCOME',tag,rec['status'],'STRICT',rec['strict_gate_pass'],flush=True)
        if not rec['strict_gate_pass']:break
    paths=[HERE/name for name in ['PLAN.md','fixed_core.py','base_oracle.py','origin_rule.py','prior_core.py','prior_oracle.py','encode.py','oracle.py','preflight.py','preflight.json','run.py','native.py','manifest.json']]
    paths+=list(HERE.glob('*_schema.json'))+list(HERE.glob('*.cnf'))
    save('result.json',dict(status='TERMINAL',actual_fit=False,outcomes=outcomes,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}))
if __name__=='__main__':main()
