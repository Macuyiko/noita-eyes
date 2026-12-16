import json
import shutil
from encode import HERE,ROOT,build,values,write,sha,digest
from oracle import physical_model,scan_cnf,encrypt
from native import IMAGE,BINARY,invoke,sat_check,save

def main():
    prior=ROOT/'experiments/naugam_slot_channels83'
    audit=json.loads((prior/'audit.json').read_bytes()); assert audit['status']=='PASS'
    for path,value in audit['hashes'].items(): assert sha(ROOT/path)==value,path
    for name in ('encode.py','oracle.py'):assert sha(HERE/name)==sha(prior/name)
    corpuspath=ROOT/'data/corpus.json';assert sha(corpuspath)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus=json.loads(corpuspath.read_bytes());full=[corpus['full'][name]for name in corpus['names']]
    assert sum(map(len,full))==1036
    actual=[r[1:]for r in full]; assert sum(map(len,actual))==1027
    sourcepath=ROOT/'experiments/naugam_binary_flow83/controls.json'
    source=json.loads(sourcepath.read_bytes())[1];assert source['seed']==850001
    source['rows']=encrypt(source['inputs'],source['key'],(83,30,11,41))
    assert list(map(len,source['rows']))==list(map(len,actual))
    save('control_source.json',source)
    inputs=HERE/'inputs';inputs.mkdir(exist_ok=True)
    schemas={}
    for tag,rows in [('actual',actual),('control',source['rows'])]:
        circuit,schema=build(rows,(83,30,11,41));cnf=write(tag,circuit,schema);schemas[tag]=schema
        shutil.copyfile(cnf,inputs/(tag+'.cnf'))
        print('BUILT',tag,schema['variables'],'variables',schema['clauses'],'clauses',flush=True)
    known=values(schemas['control'],source['key'],source['inputs'])
    certificate=scan_cnf(HERE/'control.cnf',known);physical=physical_model(schemas['control'],known)
    assert physical['key']==source['key'] and physical['inputs']==source['inputs']
    (HERE/'control_known.bin').write_bytes(known)
    save('control_known.json',dict(certificate=certificate,states=physical['states_checked'],key_sha256=digest(source['key'])))
    print('CONTROL KNOWN FULL CERTIFICATE PASS',flush=True)
    outcomes=[]
    for tag in ('actual','control'):
        schema=schemas[tag];rec=invoke(tag,600,660)
        if rec['status']=='SATISFIABLE':
            rec['validation']=sat_check(tag,schema)
            if tag=='control':
                fitted=rec['validation']['physical'];rec['key_equal']=fitted['key']==source['key']
                rec['input_matches']=sum(a==b for w,v in zip(source['inputs'],fitted['inputs'])for a,b in zip(w,v))
        if tag=='control':assert rec['status']!='UNSATISFIABLE','Contradicts known full certificate'
        outcomes.append(rec)
        print('TERMINAL',tag,rec['status'],round(rec['seconds'],3),flush=True)
        paths=[p for p in HERE.iterdir()if p.is_file()and p.name not in ('result.json',)]
        paths+=[corpuspath,sourcepath,prior/'audit.json']
        save('result.json',dict(parameter=[83,30,11,41],image=IMAGE,binary_sha256=BINARY,fit_cells=1027,actual_names=corpus['names'],held_out=0,outcomes=outcomes,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}))

if __name__=='__main__':main()
