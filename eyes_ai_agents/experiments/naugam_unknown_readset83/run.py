import gc
import json
import random
import shutil
import subprocess
from encode import HERE,ROOT,build,values,write,sha,digest
from oracle import scan_cnf,physical_model,encrypt
from native import IMAGE,BINARY,invoke,sat_check,save


def main():
    assert not(HERE/'result.json').exists(),'Frozen experiment terminal; inspect, never restart'
    assert not subprocess.check_output(['docker','ps','--format','{{.Names}}'],text=True).strip()
    previous=ROOT/'experiments/naugam_unknown_readset';audit=json.loads((previous/'audit.json').read_bytes())
    assert audit['status']=='PASS'and audit['recovery_gate_pass']
    oldresult=json.loads((previous/'result.json').read_bytes())
    for report in [audit,oldresult]:
        for path,value in report['hashes'].items():assert sha(ROOT/path)==value,path
    for name in ['encode.py','core.py','oracle.py','core_oracle.py']:assert sha(HERE/name)==sha(previous/name)
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());lengths=[len(raw['full'][name])for name in raw['names']]
    assert lengths==[99,103,118,102,137,124,119,120,114]and sum(lengths)==1036
    image=json.loads(subprocess.check_output(['docker','image','inspect',IMAGE],text=True))[0]
    assert image['Id']==IMAGE;save('image.json',image)
    binary=subprocess.check_output(['docker','run','--rm','--entrypoint','sha256sum',IMAGE,'/opt/painless/build/release/painless_release'],text=True)
    assert binary.split()[0]==BINARY;(HERE/'binary.txt').write_text(binary)
    gaps=[3]*9+[2]*28;read=[];position=0
    for gap in gaps:read.append(position);position+=gap
    assert position==83 and len(read)==37 and all((h+1)%83 not in read for h in read)
    assert all(h in read or(h-1)%83 in read or(h+1)%83 in read for h in range(83))
    rng=random.Random(870200);key=rng.sample(range(83),83)
    words=[[rng.choice(read)for _ in range(length)]for length in lengths]
    for i,word in enumerate(words):word[0]=read[i]
    param=(83,17,67);rows=encrypt(words,key,(*param,83))
    train=[row[:-23]for row in rows];training=[word[:-23]for word in words]
    assert sum(map(len,train))==829 and set(h for word in training for h in word)==set(read)
    assert set(c for row in train for c in row)==set(range(83))
    assert not any(a==b for row in rows for a,b in zip(row,row[1:]))
    source=dict(seed=870200,parameter=list(param),read_set=read,key=key,words=words,full=rows,train=train,
        reserve_each=23,key_sha256=digest(key),words_sha256=digest(words))
    save('control_source.json',source)
    c,schema=build(train,param);cnf=write('source0',c,schema)
    truth=values(schema,key,training);certificate=scan_cnf(cnf,truth);physical=physical_model(schema,truth)
    assert physical['key']==key and physical['inputs']==training
    (HERE/'source0_known.bin').write_bytes(truth)
    save('source0_known.json',dict(certificate=certificate,states=physical['states_checked'],
        key_sha256=digest(key),known_sha256=sha(HERE/'source0_known.bin')))
    print('FULL83 KNOWN CERTIFICATE PASS',schema['variables'],schema['clauses'],flush=True)
    inputs=HERE/'inputs';inputs.mkdir(exist_ok=True);shutil.copyfile(cnf,inputs/'source0.cnf')
    del c,truth;gc.collect()
    rec=invoke('source0',600,660)
    rec.update(key_equal=False,training_heads_equal=False,reserve_matches=None,recovery_gate_pass=False)
    if rec['status']=='SATISFIABLE':
        validation=sat_check('source0',schema);rec['validation']=validation
        physical=validation['physical'];rec['key_equal']=physical['key']==key
        rec['training_heads_equal']=physical['inputs']==training
        predicted=encrypt(words,physical['key'],(*param,83))
        rec['reserve_matches']=sum(a==b for row,target in zip(predicted,rows)for a,b in zip(row[-23:],target[-23:]))
        rec['recovery_gate_pass']=rec['key_equal']and rec['training_heads_equal']and rec['reserve_matches']==207
    assert rec['status']!='UNSATISFIABLE','Contradicts known full extension'
    paths=[p for p in HERE.iterdir()if p.is_file()and p.name!='result.json']+[corpus,previous/'audit.json',previous/'result.json']
    save('result.json',dict(image=IMAGE,binary_sha256=BINARY,outcome=rec,actual_cells_loaded=1036,actual_fit=False,
        model='unknown_static_independent_readset_delta1',parameter=list(param),training_cells=829,reserve_cells=207,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}))
    print('FULL83 TERMINAL',rec['status'],'GATE',rec['recovery_gate_pass'],'RESERVE',rec['reserve_matches'],flush=True)


if __name__=='__main__':main()
