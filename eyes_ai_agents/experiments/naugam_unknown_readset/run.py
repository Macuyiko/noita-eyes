import json
import shutil
import subprocess
import itertools as it
from encode import HERE,ROOT,build,values,write,sha,digest
from oracle import scan_cnf,physical_model,encrypt,independent
from native import IMAGE,BINARY,invoke,sat_check,save
from preflight import source


def main():
    assert not(HERE/'result.json').exists(),'Frozen experiment already terminal; inspect it, do not repeat'
    running=subprocess.check_output(['docker','ps','--format','{{.Names}}'],text=True)
    assert not running.strip(),running
    corpus=ROOT/'data/corpus.json'
    assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());assert sum(len(raw['full'][n])for n in raw['names'])==1036
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for path,value in pre['hashes'].items():assert sha(ROOT/path)==value,path
    image=json.loads(subprocess.check_output(['docker','image','inspect',IMAGE],text=True))[0]
    assert image['Id']==IMAGE;save('image.json',image)
    binary=subprocess.check_output(['docker','run','--rm','--entrypoint','sha256sum',IMAGE,'/opt/painless/build/release/painless_release'],text=True)
    assert binary.split()[0]==BINARY;(HERE/'binary.txt').write_text(binary)
    plant=source(870100,29,[0,3,6,9,12,15,18,21,23,25,27],2,116,87)
    assert independent(plant['read_set'],29)
    # Maximal: every missing vertex has a neighbour in R, preventing extension.
    read=set(plant['read_set'])
    assert all(h in read or(h-1)%29 in read or(h+1)%29 in read for h in range(29))
    assert set(c for row in plant['train']for c in row)==set(range(29))
    training=[w[:87]for w in plant['words']]
    assert {h for w in training for h in w}==read
    assert not any(a==b for row in plant['full']for a,b in zip(row,row[1:]))
    save('control_source.json',plant)
    c,schema=build(plant['train'],plant['parameter']);cnf=write('source0',c,schema)
    known=values(schema,plant['key'],training)
    certificate=scan_cnf(cnf,known);physical=physical_model(schema,known)
    assert physical['key']==plant['key']and physical['inputs']==training
    (HERE/'source0_known.bin').write_bytes(known)
    save('source0_known.json',dict(certificate=certificate,physical=physical,
        key_sha256=digest(plant['key']),known_sha256=sha(HERE/'source0_known.bin')))
    print('KNOWN SOURCE PASS',schema['variables'],'vars',schema['clauses'],'clauses',flush=True)
    inputs=HERE/'inputs';inputs.mkdir(exist_ok=True)
    # Only CNFs are visible to native workers. Certificates precede ALL fitting.
    shutil.copyfile(cnf,inputs/'source0.cnf');smokes=[]
    for case in pre['cases']:
        if case['tag']=='tiny2':continue # unused-mask scope already exhaustively checked
        tag=case['tag'];shutil.copyfile(HERE/(tag+'.cnf'),inputs/(tag+'.cnf'))
        rec=invoke(tag,10,30)
        assert rec['status']==('SATISFIABLE'if case['valid_keys']else'UNSATISFIABLE')
        if case['valid_keys']:rec['validation']=sat_check(tag,json.loads((HERE/(tag+'_schema.json')).read_bytes()))
        smokes.append(rec)
    save('native_preflight.json',smokes);print('NATIVE TINY PASS',flush=True)
    rec=invoke('source0',120,180)
    rec.update(key_equal=False,training_heads_equal=False,reserve_matches=None,recovery_gate_pass=False)
    if rec['status']=='SATISFIABLE':
        validation=sat_check('source0',schema);physical=validation['physical'];rec['validation']=validation
        rec['key_equal']=physical['key']==plant['key']
        rec['training_heads_equal']=physical['inputs']==training
        predicted=encrypt(plant['words'],physical['key'],(*plant['parameter'],29))
        rec['reserve_matches']=sum(a==b for row,actual in zip(predicted,plant['full'])for a,b in zip(row[87:],actual[87:]))
        rec['recovery_gate_pass']=rec['key_equal']and rec['training_heads_equal']and rec['reserve_matches']==87
    assert rec['status']!='UNSATISFIABLE','Contradicts known full extension'
    paths=[p for p in HERE.iterdir()if p.is_file()and p.name!='result.json']+[corpus]
    save('result.json',dict(image=IMAGE,binary_sha256=BINARY,outcome=rec,actual_cells_loaded=1036,actual_fit=False,
        model='unknown_static_independent_readset_delta1',parameter=plant['parameter'],
        training_cells=261,reserve_cells=87,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}))
    print('TERMINAL',rec['status'],'GATE',rec['recovery_gate_pass'],'RESERVE',rec['reserve_matches'],flush=True)


if __name__=='__main__':main()
