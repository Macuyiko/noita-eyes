import json,shutil,subprocess
import check,source
from encode import HERE,ROOT,sha,digest,build,write,values,verify_clauses
from native import IMAGE,BINARY,invoke,sat_check,save
def main():
    assert not(HERE/'source.json').exists()and not(HERE/'result.json').exists()
    live=subprocess.run(['docker','ps','--format','{{.Names}}'],capture_output=True,text=True,check=True);assert not live.stdout.strip()
    parent=ROOT/'experiments/naugam_reference_solver'
    for name in ['bare_core.py','bare_oracle.py','causal_core.py','causal_oracle.py','unique_core.py','unique_oracle.py','core_check.py']:assert sha(HERE/name)==sha(parent/name)
    assert sha(HERE/'reference_core.py')==sha(parent/'encode.py')and sha(HERE/'reference_oracle.py')==sha(parent/'oracle.py')
    assert (HERE/'native.py').read_text().replace('eyes-content-n905-','eyes-reference-n902-')==(parent/'native.py').read_text()
    old=json.loads((parent/'audit.json').read_bytes());assert old['status']=='PASS'
    for name,h in old['hashes'].items():assert sha(ROOT/name)==h,name
    info=json.loads(subprocess.run(['docker','info','--format','{{json .}}'],capture_output=True,text=True,check=True).stdout);assert info['NCPU']>=24 and info['MemTotal']>=60*2**30;save('docker_info.json',info)
    image=json.loads(subprocess.run(['docker','image','inspect',IMAGE],capture_output=True,text=True,check=True).stdout)[0];assert image['Id']==IMAGE;save('image.json',image)
    assert json.loads((parent/'binary.json').read_bytes())['sha256']==BINARY;shutil.copyfile(parent/'binary.json',HERE/'binary.json')
    pre=check.small();src=source.construct();save('source.json',src)
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][n]for n in raw['names']];assert sum(map(len,actual))==1036
    schemas={};formulas=[]
    for tag,rows in [('control',src['rows']),('actual',actual)]:
        c,z=build(rows,source.PARAM,source.assignments(rows));write(tag,c,z);schemas[tag]=z
        assert len(z['condition']['pins'])==12 and len(z['condition']['units'])==144
        if tag=='control':
            truth=values(z,src['key'],src['words']);verify_clauses(c.clauses,truth);(HERE/'control_known.bin').write_bytes(truth)
        del c;formulas.append(check.exact(tag));print('FORMULA',tag,z['variables'],z['clauses'],'knowninputs60 derivedpins12',flush=True)
    cert=check.source();save('before_native.json',dict(status='PASS',small=pre,source=cert,formulas=formulas))
    files=list(HERE.glob('*.py'))+[HERE/name for name in ['PLAN.md','preflight.json','setup_correction.json','before_native.json','source.json','control_known.bin','control.cnf','control_schema.json','actual.cnf','actual_schema.json']]+[ROOT/'data/corpus.json',ROOT/'experiments/naugam_content_prefix/audit.json']
    frozen={str(p.relative_to(ROOT)):sha(p)for p in files}
    save('manifest.json',dict(parameter=source.PARAM,seed=905000,source_hashes=dict(key=digest(src['key']),words=digest(src['words']),rows=digest(src['rows'])),
                             guessed_A3='this is the ',guessed_B6='the ',input_chart='abcdefghijklmnopqrstuvwxyz.,!? ',extra_heads31to37='unidentified',actual_cells=1036,
                             coordinates='zero-based/header-inclusive/half-open',all_actual_exposed=True,post_N904_selection=True,hashes=frozen))
    frozen[str((HERE/'manifest.json').relative_to(ROOT))]=sha(HERE/'manifest.json')
    inputs=HERE/'inputs';inputs.mkdir()
    for tag in ['control','actual']:shutil.copyfile(HERE/(tag+'.cnf'),inputs/(tag+'.cnf'))
    print('ALLSOURCE/TRIE/ACTUAL69KNOWNCELLS/CLAUSES/STATES/CONDITION PASS BEFORE NATIVE',flush=True)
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
    assert rec['status']in ['SATISFIABLE','UNKNOWN'],'Known source contradicted or native missing status'
    outcomes.append(rec);save('progress.json',outcomes);print('TERMINAL control',rec['status'],'strictgate',gate,rec['seconds'],flush=True)
    if gate:
        rec=invoke('actual',600,660)
        if rec['status']=='SATISFIABLE':rec['validation']=sat_check('actual',schemas['actual'])
        outcomes.append(rec);save('progress.json',outcomes);print('TERMINAL actual',rec['status'],rec['seconds'],flush=True)
    save('result.json',dict(status='TERMINAL',parameter=source.PARAM,source_seed=905000,strict_gate=gate,actual_run=gate,smokes=smokes,outcomes=outcomes,image=IMAGE,binary=BINARY,hashes=frozen))
if __name__=='__main__':main()
