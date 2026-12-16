import json,subprocess,sys,time
from core import HERE,ROOT,call,loadlib,save,sha,check_suffix,encrypt,decode

def main():
    assert not(HERE/'result.json').exists()
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for path,value in pre['hashes'].items():assert sha(ROOT/path)==value
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());assert sum(len(raw['full'][n])for n in raw['names'])==1036
    smallpath=ROOT/'experiments/naugam_flow29/controls.json';small=json.loads(smallpath.read_bytes())[0];assert small['seed']==848000
    sourcepath=ROOT/'experiments/naugam_two_card_tree/sources.json';source=json.loads(sourcepath.read_bytes())[1];assert source['seed']==827000
    rows83=encrypt(source['inputs'],source['key'],[83,34,7,41])
    assert rows83==json.loads((ROOT/'experiments/naugam_fixed_origin_s7/control_rows.json').read_bytes())
    cases=[('small',small['train'],[29,12,2,14],small['key'],[w[:87]for w in small['words']],30,1000000,60),
           ('control',rows83,[83,34,7,41],source['key'],source['inputs'],120,5000000,180)]
    lib=loadlib();known=[]
    for tag,rows,param,key,words,seconds,cap,outer in cases:
        assert encrypt(words,key,param)==rows and decode(rows,key,param)==words
        path=HERE/(tag+'_suffix.bin')
        precompute=call(lib,rows,param,cap=0,dump=path);assert precompute['status']==2
        suffix=check_suffix(path,rows,param)
        request=dict(rows=rows,parameter=param,seconds=seconds,nodes=cap,jobs=16)
        save(tag+'_request.json',request);known.append(dict(tag=tag,suffix=suffix,key_hash=sha_bytes(key),inputs_hash=sha_bytes(words)))
    save('known.json',known);print('ALL FULL SOURCES AND SUFFIX ENTRIES VERIFIED BEFORE SEARCH',flush=True)
    outcomes=[]
    for tag,rows,param,key,words,seconds,cap,outer in cases:
        assert not(HERE/(tag+'_worker.json')).exists();start=time.perf_counter()
        external=False
        try:
            with (HERE/(tag+'.log')).open('w')as log:
                rec=subprocess.run([sys.executable,'-B',str(HERE/'worker.py'),tag],stdout=log,stderr=subprocess.STDOUT,timeout=outer)
            assert rec.returncode==0
        except subprocess.TimeoutExpired:external=True
        if external:out=dict(tag=tag,status='UNKNOWN',external_guard=True,strict_gate_pass=False)
        else:
            native=json.loads((HERE/(tag+'_worker.json')).read_bytes());out=dict(tag=tag,status=native['status'],external_guard=False,strict_gate_pass=False)
            if native['first_key']is not None:
                returned=native['first_key'];assert sorted(returned)==list(range(param[0]))
                decoded=decode(rows,returned,param);assert decoded is not None
                out.update(key_equal=returned==key,heads_equal=decoded==words)
                out['strict_gate_pass']=out['key_equal']and out['heads_equal']
                if tag=='small':
                    prediction=encrypt(small['words'],returned,param)
                    matches=sum(a==b for row,target in zip(prediction,small['full'])for a,b in zip(row[87:],target[87:]))
                    out['reserve_matches']=matches;out['strict_gate_pass']&=matches==87
        out['seconds']=time.perf_counter()-start;outcomes.append(out);save(tag+'_outcome.json',out);print(json.dumps(out),flush=True)
        if not out['strict_gate_pass']:break
    files=[HERE/name for name in ['PLAN.md','search.c','search.dll','core.py','proofs.py','build.json','preflight.py','preflight.json','run.py','worker.py','known.json','small_request.json','control_request.json']]
    files+=list(HERE.glob('*_proof*.bin'))
    files+=[corpus,smallpath,sourcepath]
    save('result.json',dict(status='TERMINAL',actual_fit=False,outcomes=outcomes,hashes={str(p.relative_to(ROOT)):sha(p)for p in files}))

def sha_bytes(obj):
    import hashlib
    return hashlib.sha256(json.dumps(obj,separators=(',',':')).encode()).hexdigest()
if __name__=='__main__':main()
