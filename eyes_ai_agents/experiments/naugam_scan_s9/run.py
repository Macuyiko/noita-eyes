import concurrent.futures as cf
import gc
import json
import shutil
import subprocess
from encode import HERE,ROOT,build,values,write,sha,digest
from oracle import encrypt,physical_model,scan_cnf
from native import IMAGE,BINARY,invoke,sat_check,save

def main():
    assert not(HERE/'result.json').exists(),'Do not rerun a frozen pair'
    assert not subprocess.check_output(['docker','ps','--format','{{.Names}}'],text=True).strip()
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for path,value in pre['hashes'].items():assert sha(ROOT/path)==value,path
    prior=ROOT/'experiments/naugam_eyes_included'
    for name in ('encode.py','oracle.py'):assert sha(HERE/name)==sha(prior/name)
    audit=json.loads((prior/'audit.json').read_bytes());assert audit['status']=='PASS'and audit['cases'][1]['key_equal']
    for path,value in audit['hashes'].items():assert sha(ROOT/path)==value,path
    info=json.loads(subprocess.check_output(['docker','info','--format','{{json .}}'],text=True));assert info['NCPU']==24 and info['MemTotal']>=60*2**30;save('docker_info.json',info)
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());actual=[raw['full'][n]for n in raw['names']];assert sum(map(len,actual))==1036
    oldpath=ROOT/'experiments/naugam_offsets/reset_result.json';old=json.loads(oldpath.read_bytes())
    for path,value in old['hashes'].items():assert sha(ROOT/path)==value,path
    candidates=sorted([dict(d=r['d'],s=r['s'])for r in old['results']['raw0_gap0']if r['status']=='open'and r['k']==41 and(r['d']+r['s'])%83==41],key=lambda r:r['s'])
    assert len(candidates)==74
    previous_path=ROOT/'experiments/naugam_fixed_origin_s7/coverage.json'
    previous=json.loads(previous_path.read_bytes())
    for path,value in previous['hashes'].items():assert sha(ROOT/path)==value,path
    done={row['parameter']['s']for row in previous['included_cases']if row['actual_status']!='UNRUN'}
    assert done=={1,2,3,4,5,6,7,8,11}
    remaining=[r for r in candidates if r['s']not in done];batch=remaining[:1]
    assert remaining==previous['remaining_order'] and batch==[dict(d=32,s=9)]
    save('manifest.json',dict(candidates=candidates,previously_tested_s=sorted(done),remaining_order=remaining,batch=batch,framing='included',hashes={str(p.relative_to(ROOT)):sha(p)for p in [oldpath,corpus,previous_path]}))
    sourcepath=ROOT/'experiments/naugam_two_card_tree/sources.json';source=json.loads(sourcepath.read_bytes())[1];assert source['seed']==827000 and not source['external']
    save('source_original.json',source);inputs=HERE/'inputs';inputs.mkdir(exist_ok=True);controlrows={}
    for param in batch:
        d,s=param['d'],param['s'];parameter=(83,d,s,41);full=encrypt(source['inputs'],source['key'],parameter);controlrows[str(s)]=full
        assert set(x for row in full for x in row)==set(range(83))and not any(a==b for row in full for a,b in zip(row,row[1:]))
        assert list(map(len,full))==list(map(len,actual));paths=[]
        for kind,rows in [('actual',actual),('control',full)]:
            tag=f's{s}_{kind}';circuit,schema=build(rows,parameter);cnf=write(tag,circuit,schema);paths.append(schema['paths'])
            if kind=='control':
                truth=values(schema,source['key'],source['inputs']);certificate=scan_cnf(cnf,truth);physical=physical_model(schema,truth)
                assert physical['key']==source['key']and physical['inputs']==source['inputs']
                (HERE/(tag+'_known.bin')).write_bytes(truth);save(tag+'_known.json',dict(certificate=certificate,states=physical['states_checked'],key_sha256=digest(source['key'])))
            shutil.copyfile(cnf,inputs/(tag+'.cnf'));print('BUILT',tag,schema['variables'],schema['clauses'],flush=True);del circuit,schema;gc.collect()
        assert paths[0]==paths[1]
    save('control_rows.json',controlrows);print('FULL KNOWN CERTIFICATE PASSES BEFORE SEARCH',flush=True)
    outcomes=[]
    for param in batch:
        s=param['s'];pair=[]
        with cf.ThreadPoolExecutor(max_workers=2)as pool:
            jobs={pool.submit(invoke,f's{s}_{kind}',600,660):kind for kind in ('actual','control')}
            for future in cf.as_completed(jobs):
                kind=jobs[future];native=future.result();tag=native['tag']
                if native['status']=='SATISFIABLE':
                    schema=json.loads((HERE/(tag+'_schema.json')).read_bytes());native['validation']=sat_check(tag,schema)
                    if kind=='control':
                        physical=native['validation']['physical'];native['key_equal']=physical['key']==source['key'];native['input_matches']=sum(a==b for row,word in zip(physical['inputs'],source['inputs'])for a,b in zip(row,word))
                pair.append(dict(kind=kind,parameter=param,native=native));save(f's{s}_progress.json',pair)
                print('TERMINAL',tag,native['status'],round(native['seconds'],3),flush=True)
        pair.sort(key=lambda row:row['kind']);outcomes.extend(pair)
        assert all(row['native']['status']!='UNSATISFIABLE'for row in pair if row['kind']=='control'),'Contradicts known positive CNF'
        paths=[p for p in HERE.iterdir()if p.is_file()and p.name!='result.json']+[corpus,oldpath,sourcepath,prior/'audit.json']
        save('result.json',dict(image=IMAGE,binary_sha256=BINARY,framing='included',actual_cells=1036,outcomes=outcomes,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}))
        if any(row['kind']=='actual'and row['native']['status']=='SATISFIABLE'for row in pair):break

if __name__=='__main__':main()
