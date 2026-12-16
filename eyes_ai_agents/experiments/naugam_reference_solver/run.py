import json,shutil,subprocess
import check
from encode import HERE,ROOT,sha,digest,append_file,extend
from native import IMAGE,BINARY,invoke,sat_check,save

def main():
    assert not(HERE/'result.json').exists()and not(HERE/'source.json').exists()
    live=subprocess.run(['docker','ps','--format','{{.Names}}'],capture_output=True,text=True,check=True);assert not live.stdout.strip()
    parent=check.PARENT;old=json.loads((parent/'audit.json').read_bytes());assert old['status']=='PASS'
    for name,h in old['hashes'].items():assert sha(ROOT/name)==h,name
    assert not old['strict_gate']and not old['actual_run']
    for name in ['bare_core.py','bare_oracle.py','causal_core.py','causal_oracle.py','core_check.py','source_auditor.py']:
        assert sha(HERE/name)==sha(parent/name)
    assert sha(HERE/'unique_core.py')==sha(parent/'encode.py')and sha(HERE/'unique_oracle.py')==sha(parent/'oracle.py')
    assert (HERE/'native.py').read_text().replace('eyes-reference-n902-','eyes-unique-n900-')==(parent/'native.py').read_text()
    info=json.loads(subprocess.run(['docker','info','--format','{{json .}}'],capture_output=True,text=True,check=True).stdout)
    assert info['NCPU']>=24 and info['MemTotal']>=60*2**30;save('docker_info.json',info)
    image=json.loads(subprocess.run(['docker','image','inspect',IMAGE],capture_output=True,text=True,check=True).stdout)[0]
    assert image['Id']==IMAGE;save('image.json',image)
    assert json.loads((parent/'binary.json').read_bytes())['sha256']==BINARY;shutil.copyfile(parent/'binary.json',HERE/'binary.json')
    pre=check.small();shutil.copyfile(parent/'source.json',HERE/'source.json');schemas={};formulas=[]
    for tag in ['control','actual']:
        z=append_file(tag,parent/(tag+'.cnf'),json.loads((parent/(tag+'_schema.json')).read_bytes()));schemas[tag]=z
        formulas.append(check.exact(tag,parent));print('FORMULA',tag,z['variables'],z['clauses'],'reference edges',len(z['reference']['edges']),flush=True)
    src=json.loads((HERE/'source.json').read_bytes());known=extend(schemas['control'],(parent/'control_known.bin').read_bytes(),src['key'])
    (HERE/'control_known.bin').write_bytes(known);cert=check.source()
    save('before_native.json',dict(status='PASS',small=pre,formulas=formulas,source=cert,parent_audit_sha256=sha(parent/'audit.json')))
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());assert sum(map(len,raw['full'].values()))==1036
    assert schemas['actual']['rows']==[raw['full'][n]for n in raw['names']]
    paths=list(HERE.glob('*.py'))+[HERE/name for name in ['PLAN.md','preflight.json','before_native.json','source.json','control_known.bin','control.cnf','control_schema.json','actual.cnf','actual_schema.json']]+[ROOT/'data/corpus.json',parent/'audit.json',parent/'result.json',ROOT/'experiments/naugam_reference_lemma/audit.json']
    frozen={str(p.relative_to(ROOT)):sha(p)for p in paths}
    save('manifest.json',dict(parameter=[83,33,8,41],source_seed=899000,old_actual_status='UNKNOWN',actual_cells=1036,
                             corpus_sha256=sha(ROOT/'data/corpus.json'),source_sha256=sha(HERE/'source.json'),key_sha256=digest(src['key']),words_sha256=digest(src['words']),
                             source_truth_prefix_unchanged=True,coordinates='zero-based/header-inclusive/half-open',all_actual_exposed=True,hashes=frozen))
    frozen[str((HERE/'manifest.json').relative_to(ROOT))]=sha(HERE/'manifest.json')
    inputs=HERE/'inputs';inputs.mkdir()
    for tag in ['actual','control']:shutil.copyfile(HERE/(tag+'.cnf'),inputs/(tag+'.cnf'))
    print('FULL OLD CLAUSE PREFIXES/ALL SOURCE STATES/REFERENCE EXTENSION PASS BEFORE NATIVE',flush=True)
    smokes=[]
    for tag,positive in [('tiny0',True),('tiny1',False),('tiny4',True)]:
        shutil.copyfile(HERE/(tag+'.cnf'),inputs/(tag+'.cnf'));rec=invoke(tag,10,30)
        assert rec['status']==('SATISFIABLE'if positive else'UNSATISFIABLE')
        if positive:rec['validation']=sat_check(tag,json.loads((HERE/(tag+'_schema.json')).read_bytes()))
        smokes.append(rec)
    save('smokes.json',smokes);outcomes=[];gate=False;rec=invoke('control',600,660)
    if rec['status']=='SATISFIABLE':
        rec['validation']=sat_check('control',schemas['control']);p=rec['validation']['physical']
        rec.update(key_equal=p['key']==src['key'],heads_equal=p['inputs']==src['words']);gate=rec['key_equal']and rec['heads_equal']
    assert rec['status']in ['SATISFIABLE','UNKNOWN'],'Known full certificate contradicted or native status missing'
    outcomes.append(rec);save('progress.json',outcomes);print('TERMINAL control',rec['status'],'strictgate',gate,rec['seconds'],flush=True)
    if gate:
        rec=invoke('actual',600,660)
        if rec['status']=='SATISFIABLE':rec['validation']=sat_check('actual',schemas['actual'])
        outcomes.append(rec);save('progress.json',outcomes);print('TERMINAL actual',rec['status'],rec['seconds'],flush=True)
    save('result.json',dict(status='TERMINAL',parameter=[83,33,8,41],source_seed=899000,strict_gate=gate,actual_run=gate,
                           smokes=smokes,outcomes=outcomes,image=IMAGE,binary=BINARY,hashes=frozen))
if __name__=='__main__':main()
