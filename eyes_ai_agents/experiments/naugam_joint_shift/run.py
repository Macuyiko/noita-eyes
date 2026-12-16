import json
import shutil
from encode import HERE,ROOT,build,values,write,sha,digest
from oracle import encrypt,scan_cnf,physical_model
from native import IMAGE,BINARY,invoke,sat_check,save

def main():
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());assert sum(len(raw['full'][n])for n in raw['names'])==1036
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for path,value in pre['hashes'].items():assert sha(ROOT/path)==value,path
    inputs=HERE/'inputs';inputs.mkdir(exist_ok=True);natives=[]
    for case in pre['cases']:
        tag=case['tag'];shutil.copyfile(HERE/(tag+'.cnf'),inputs/(tag+'.cnf'))
        native=invoke(tag,10,30);assert native['status']==('SATISFIABLE'if case['feasible']else'UNSATISFIABLE')
        if case['feasible']:native['validation']=sat_check(tag,json.loads((HERE/(tag+'_schema.json')).read_bytes()))
        natives.append(native)
    save('native_preflight.json',natives);print('NATIVE TINY PASS',flush=True)
    sourcepath=ROOT/'experiments/naugam_slot_channels/controls.json';sources=json.loads(sourcepath.read_bytes())
    controls=[]
    for i,src in enumerate(sources):
        s=(2,5)[i];full=encrypt(src['words'],src['key'],(29,(14-s)%29,s,14));train=[row[:87]for row in full]
        assert sum(map(len,train))==261 and sum(map(len,full))==348
        assert set(x for row in train for x in row)==set(range(29))
        assert set(h for word in src['words']for h in word[:87])==set(range(14))
        if i==0:assert full==src['full']and train==src['train']
        controls.append(dict(seed=src['seed'],key=src['key'],shift=s,words=src['words'],full=full,train=train))
    save('controls.json',controls);outcomes=[]
    for i,source in enumerate(controls):
        tag='source'+str(i);c,schema=build(source['train'],(29,14));cnf=write(tag,c,schema)
        truth=values(schema,source['key'],source['shift']);certificate=scan_cnf(cnf,truth);physical=physical_model(schema,truth)
        assert physical['inputs']==[w[:87]for w in source['words']]
        (HERE/(tag+'_known.bin')).write_bytes(truth);save(tag+'_known.json',dict(certificate=certificate,key_sha256=digest(source['key']),shift=source['shift']))
        shutil.copyfile(cnf,inputs/(tag+'.cnf'));print('BUILT',tag,schema['variables'],'variables',schema['clauses'],'clauses',flush=True)
        native=invoke(tag,120,180);assert native['status']!='UNSATISFIABLE','Contradicts known complete certificate'
        if native['status']=='SATISFIABLE':
            native['validation']=sat_check(tag,schema);fitted=native['validation']['physical']
            native['key_equal']=fitted['key']==source['key'];native['shift_equal']=fitted['shift']==source['shift']
            native['training_heads_equal']=fitted['inputs']==[w[:87]for w in source['words']]
            predicted=encrypt(source['words'],fitted['key'],(29,fitted['distance'],fitted['shift'],14))
            native['reserve_matches']=sum(a==b for r,v in zip(predicted,source['full'])for a,b in zip(r[87:],v[87:]))
        outcomes.append(native);print('TERMINAL',tag,native['status'],'shift',native.get('shift_equal'),'reserve',native.get('reserve_matches'),flush=True)
        paths=[p for p in HERE.iterdir()if p.is_file()and p.name!='result.json']+[corpus,sourcepath]
        save('result.json',dict(image=IMAGE,binary_sha256=BINARY,mode='unknown_S_D_equals_K_minus_S',actual_fit=False,outcomes=outcomes,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}))
        if native['status']!='SATISFIABLE':break

if __name__=='__main__':main()
