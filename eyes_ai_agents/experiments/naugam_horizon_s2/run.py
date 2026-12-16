import gc,json,shutil,subprocess
from encode import HERE,ROOT,sha,digest,build,values,write,verify_clauses
from oracle import physical_model
from source import generate
from native import invoke,sat_check,save,IMAGE,BINARY
import check

def main():
    assert not(HERE/'result.json').exists()and not(HERE/'source.json').exists()
    live=subprocess.run(['docker','ps','--format','{{.Names}}'],capture_output=True,text=True,check=True);assert not live.stdout.strip()
    prior=ROOT/'experiments/naugam_window37';base=ROOT/'experiments/naugam_core_s7_revisit'
    copied=['fixed_core.py','base_oracle.py','prior_core.py','prior_oracle.py','nested_core.py','nested_oracle.py','prior_check.py','optional_check.py','source_check.py','source.py','native_check.py']
    for name in copied:assert sha(HERE/name)==sha(prior/name),name
    assert sha(HERE/'maximal_core.py')==sha(prior/'encode.py')and sha(HERE/'maximal_oracle.py')==sha(prior/'oracle.py')
    assert (HERE/'native.py').read_text().replace('eyes-horizon-n896-','eyes-window37-n894-')==(prior/'native.py').read_text()
    old=(prior/'check.py').read_text()
    old=old.replace("assert not stream.read()and extra==z['maximal_added_clauses']and z['clauses']==z['optional_core_clauses']+extra","assert extra==z['maximal_added_clauses']and z['horizon_base_clauses']==z['optional_core_clauses']+extra")
    old=old.replace("return dict(tag=tag,variables=z['variables'],clauses=z['clauses'],maximal_added=extra,optional_checked=base['clauses'])","return dict(tag=tag,variables=z['variables'],clauses=z['horizon_base_clauses'],maximal_added=extra,optional_checked=base['clauses'])")
    assert (HERE/'maximal_check.py').read_text()==old
    proof=ROOT/'experiments/naugam_opening_horizon';proof_audit=json.loads((proof/'audit.json').read_bytes());assert proof_audit['status']=='PASS'
    for p,v in proof_audit['hashes'].items():assert sha(ROOT/p)==v,p
    assert sha(proof/'THEOREM.md')==json.loads((proof/'input_hashes.json').read_bytes())['theorem_sha256']
    cases=check.inventory();save('scope_inventory.json',dict(ordered_survivors=cases,selected=cases[1],not_full_keys=True))
    info=json.loads(subprocess.run(['docker','info','--format','{{json .}}'],capture_output=True,text=True,check=True).stdout);assert info['NCPU']>=24 and info['MemTotal']>=60*2**30;save('docker_info.json',info)
    image=json.loads(subprocess.run(['docker','image','inspect',IMAGE],capture_output=True,text=True,check=True).stdout)[0];assert image['Id']==IMAGE;save('image.json',image)
    assert json.loads((base/'binary.json').read_bytes())['sha256']==BINARY;shutil.copyfile(base/'binary.json',HERE/'binary.json')
    small=check.small();print('INDEPENDENT SMALL GATE PASS',flush=True)
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());actual=[raw['full'][name]for name in raw['names']];assert sum(map(len,actual))==1036
    parameter=[83,35,2,37];source=generate(actual,parameter,896000);save('source.json',source)
    c,z=build(source['rows'],parameter);write('control',c,z);truth=values(z,source['key'],source['words']);verify_clauses(c.clauses,truth);physical_model(z,truth)
    (HERE/'control_known.bin').write_bytes(truth);del c;gc.collect()
    exact=check.exact('control');cert=check.source_certificate();save('before_native.json',dict(small=small,exact=exact,source_certificate=cert))
    save('manifest.json',dict(parameter=parameter,seed=896000,source_hashes=dict(key=digest(source['key']),words=digest(source['words']),rows=digest(source['rows'])),actual_exposed=True,actual_cells=1036,actual_prefix_used=54,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[corpus,proof/'audit.json',proof/'THEOREM.md',prior/'scope_result.json',HERE/'source.json',HERE/'control.cnf',HERE/'control_schema.json',HERE/'before_native.json']}))
    files=list(HERE.glob('*.py'))+[HERE/name for name in ['PLAN.md','preflight.json','source.json','control_known.bin','control.cnf','control_schema.json','manifest.json','scope_inventory.json','before_native.json']]
    hashes={str(p.relative_to(ROOT)):sha(p)for p in files};inputs=HERE/'inputs';inputs.mkdir();shutil.copyfile(HERE/'control.cnf',inputs/'control.cnf')
    print('SOURCE/ALL CLAUSES/1037 STATES/EXACT FORMULA PASS BEFORE NATIVE',z['variables'],z['clauses'],flush=True)
    smokes=[]
    for tag,positive in [('tiny14',True),('tiny1',False),('tiny15',True)]:
        shutil.copyfile(HERE/(tag+'.cnf'),inputs/(tag+'.cnf'));rec=invoke(tag,10,30);assert rec['status']==('SATISFIABLE'if positive else'UNSATISFIABLE')
        if positive:rec['validation']=sat_check(tag,json.loads((HERE/(tag+'_schema.json')).read_bytes()))
        smokes.append(rec)
    save('smokes.json',smokes);outcomes=[];rec=invoke('control',600,660);gate=False
    if rec['status']=='SATISFIABLE':
        rec['validation']=sat_check('control',z);phys=rec['validation']['physical'];gate=phys['key']==source['key']and phys['inputs']==source['words']
        rec.update(key_equal=phys['key']==source['key'],heads_equal=phys['inputs']==source['words'])
    assert rec['status']in ['UNKNOWN','SATISFIABLE'],'Positive full certificate contradicted or missing native status'
    outcomes.append(rec);save('progress.json',outcomes);print('TERMINAL control',rec['status'],'strictgate',gate,rec['seconds'],flush=True)
    if gate:
        c,z=build(actual,parameter);write('actual',c,z);del c;gc.collect();check.exact('actual')
        shutil.copyfile(HERE/'actual.cnf',inputs/'actual.cnf');rec=invoke('actual',600,660)
        if rec['status']=='SATISFIABLE':rec['validation']=sat_check('actual',z)
        outcomes.append(rec);save('progress.json',outcomes);print('TERMINAL actual',rec['status'],rec['seconds'],flush=True)
        for p in[HERE/'actual.cnf',HERE/'actual_schema.json']:hashes[str(p.relative_to(ROOT))]=sha(p)
    save('result.json',dict(status='TERMINAL',parameter=parameter,strict_gate=gate,actual_run=gate,smokes=smokes,outcomes=outcomes,image=IMAGE,binary=BINARY,hashes=hashes))
if __name__=='__main__':main()
