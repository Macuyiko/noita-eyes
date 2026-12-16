import ctypes,hashlib,json,time
import numpy as np
from project import HERE,ROOT,sha,save

def main():
    start=time.perf_counter();result=json.loads((HERE/'result.json').read_bytes())
    assert result['status']=='PASS' and result['parameter']==[83,34,7,41]
    for path,digest in result['hashes'].items():assert sha(ROOT/path)==digest,path
    raw=json.loads((ROOT/'data/corpus.json').read_bytes())
    actual=[raw['full'][n]for n in raw['names']]
    source=json.loads((ROOT/'experiments/naugam_two_card_tree/sources.json').read_bytes())[1]
    control=json.loads((ROOT/'experiments/naugam_fixed_origin_s7/control_rows.json').read_bytes())
    # Independent full physical reencryption; source is not a hidden-key test.
    assert sorted(source['key'])==list(range(83))
    for inputs,row in zip(source['inputs'],control):
        state=source['key'].copy();out=[]
        for h in inputs:
            assert 0<=h<41;out.append(state[h]);q=(h+34)%83
            state[h],state[q]=state[q],state[h]
            state=state[76:]+state[:76]
        assert out==row
    lib=ctypes.CDLL(str(HERE/'reference.dll'))
    lib.check.argtypes=[ctypes.c_int]*4+[ctypes.POINTER(ctypes.c_int)]*3+[ctypes.c_int,ctypes.c_char_p,ctypes.POINTER(ctypes.c_ubyte),ctypes.c_double]
    lib.check.restype=ctypes.c_longlong
    checks=[]
    for rec,rows in zip(result['cases'],[control,actual]):
        assert rec['cells']==sum(map(len,rows))==1036 and len(rows)==9
        freq={c:sum(row.count(c)for row in rows)for c in range(83)}
        labels=sorted(freq,key=lambda c:(-freq[c],c))[:3];assert labels==rec['labels']
        path=HERE/(rec['name']+'_layers.bin');rootpath=HERE/(rec['name']+'_roots.bin')
        assert sha(path)==rec['layer_sha256'] and sha(rootpath)==rec['root_sha256']
        assert path.stat().st_size==1036*((83**3+7)//8)
        ints=lambda x:(ctypes.c_int*len(x))(*x)
        out=(ctypes.c_ubyte*(83**3))()
        count=lib.check(83,34,7,41,ints(labels),ints([c for r in rows for c in r]),
                        ints(list(map(len,rows))),9,str(path).encode(),out,300.)
        assert count==1036
        packed=np.packbits(np.frombuffer(out,dtype=np.uint8),bitorder='little').tobytes()
        assert packed==rootpath.read_bytes() and sum(out)==rec['intersection']
        if rec['name']=='control':
            x,y,z=[source['key'].index(c)for c in labels]
            assert out[(x*83+y)*83+z] and rec['known_states']==1036
        checks.append(dict(name=rec['name'],all_layers_and_root_exact=True,intersection=sum(out)))
    digest=lambda obj:hashlib.sha256(json.dumps(obj,separators=(',',':')).encode()).hexdigest()
    audit=dict(status='PASS',cases=checks,source_key_sha256=digest(source['key']),
        source_inputs_sha256=digest(source['inputs']),actual_rows_sha256=digest(actual),
        control_rows_sha256=digest(control),digest_serialization='JSON compact separators, UTF-8',
        whole_run_outer_guard_enforced=False,
        budget_note='Per-implementation 300s checks enforced; planned whole-run 900s outer watchdog was omitted. All full runs completed in under 20s; no partial result used.',
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'result.json',HERE/'preflight.json',HERE/'check.py',HERE/'PLAN.md',HERE/'project.py',HERE/'reference.c',HERE/'reference.dll',HERE/'build.json']})
    if (HERE/'audit.json').exists():assert json.loads((HERE/'audit.json').read_bytes())==audit
    else:save('audit.json',audit)
    print(json.dumps(dict(status='PASS',cases=checks,seconds=time.perf_counter()-start)))
if __name__=='__main__':main()
