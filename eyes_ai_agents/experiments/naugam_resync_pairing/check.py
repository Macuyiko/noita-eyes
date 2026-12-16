import hashlib
import importlib.util
import json
import re
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
spec=importlib.util.spec_from_file_location('independent_joint_replay',ROOT/'experiments/naugam_joint_resync/check.py')
C=importlib.util.module_from_spec(spec); spec.loader.exec_module(C)

def geom_check(lib):
    good=set(); checked=0
    for kind in range(3):
        for a in range(83):
            for b in range(83):
                ct=([a,(a+33)%83,b,(b+33)%83] if kind==0 else
                    [a,b,(a+33)%83,(b+33)%83] if kind==1 else
                    [a,b,(b+33)%83,(a+33)%83])
                if len(set(ct))<4: continue
                pos=list(range(83)); heads=[]
                for eye in ct:
                    h=pos[eye]; heads.append(h); partner=(h+33)%83
                    pos=[((partner if x==h else h if x==partner else x)+8)%83 for x in pos]
                assert pos==[(c+32)%83 for c in range(83)]
                formula=([a,a+8,b+16,b+24] if kind==0 else
                         [a,b+8,a+16,b+24] if kind==1 else
                         [a,b+8,b+16,a+24])
                assert heads==[x%83 for x in formula]
                if max(heads)<41: good.add(tuple(heads))
                checked+=1
    expected=set()
    for hh in lib:
        pos=list(range(83)); out=[]
        for h in hh:
            eye=pos.index(h); out.append(eye); j=(h+33)%83
            pos=[((j if x==h else h if x==j else x)+8)%83 for x in pos]
        if len(set(out))==4: expected.add(hh)
    assert good==expected and len(good)==2208 and checked==19920
    return dict(geometric_cases=checked,distinct_output_identity_words=len(good),all_identity_words=len(lib))

def main():
    r=json.loads((HERE/'result.json').read_bytes())
    for path,h in r['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    pre=geom_check(C.identities()); assert pre==r['preflight']
    src=json.loads((ROOT/'experiments/naugam_joint_resync/sources.json').read_bytes())
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes()); raw=[corpus['full'][n] for n in corpus['names']]
    assert sum(map(len,raw))==1036
    cases=[('source'+str(i),src[i]['rows'],x) for i,x in enumerate(r['controls'])]
    if r['target'] is not None: cases.append(('actual',[row[1:50] for row in raw[:2]],r['target']))
    cells=0; native=[]
    for name,rows,fit in cases:
        inp=json.loads((HERE/(name+'.input.json')).read_bytes())
        oldinp=json.loads((ROOT/'experiments/naugam_joint_resync'/(name+'.input.json')).read_bytes())
        assert inp==oldinp and inp['rows']==rows
        assert fit['input_hash']==C.digest(rows) and fit['workers']==16 and fit['ortools']=='9.15.6755'
        receipt=json.loads((HERE/(name+'.receipt.json')).read_bytes())
        assert receipt['returncode']==0 and not receipt['external_guard']
        log=(HERE/(name+'.log')).read_text(); assert '16 workers' in log
        started=bool(re.search(r'Starting search at [\d.]+s',log))
        if fit.get('physical_replay'):
            assert fit['key_hash']==C.digest(fit['key'])
            cells+=C.replay(rows,fit['key'],fit['inputs'])
        native.append(dict(name=name,status=fit['status'],search_started=started,receipt=receipt))
    if r['target'] and r['target'].get('physical_replay'):
        fit=r['target']; expected=[]
        for row in raw[:2]:
            pos={c:i for i,c in enumerate(fit['key'])}; legal=0; first=None
            for raw_index,eye in enumerate(row[1:],1):
                h=pos[eye]
                if h>=41: first=dict(raw=raw_index,output=eye,head=h); break
                pos=C.advance(pos,eye); legal+=1
            expected.append(dict(first_illegal=first,legal_cells=legal,total_payload=len(row)-1))
        extension=json.loads((HERE/'extension.json').read_bytes())
        assert extension==dict(key_hash=fit['key_hash'],results=expected)
        assert all(x['first_illegal'] is None or x['first_illegal']['raw']>=50 for x in expected)
    audit=dict(status='PASS',independent_preflight=pre,returned_witness_cells=cells,native=native,
        result_hash=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
        checker_hash=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        replay_helper_hash=hashlib.sha256(Path(C.__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n'); print(json.dumps(audit,indent=2))

if __name__=='__main__': main()
