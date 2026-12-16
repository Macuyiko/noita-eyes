import hashlib
import json
import random
import sys
import time
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'experiments/naugam_swap_flow'))
from check import check_primal,replay,valid,graph

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x): return hashlib.sha256(json.dumps(x,separators=(',',':'),sort_keys=True).encode()).hexdigest()

def input_oracle(payload,seed):
    # Prefix identities and random heads reconstructed without producer trie.
    rng=random.Random(seed); key=rng.sample(range(83),83); index={():0}; children=[[]]
    for row in payload:
        word=()
        for label in row:
            new=word+(label,)
            if new not in index:
                index[new]=len(index); children.append([]); children[index[word]].append(new)
            word=new
    heads={}
    for family in children:
        for prefix,h in zip(family,rng.sample(range(41),len(family))): heads[prefix]=h
    words=[[heads[tuple(row[:n])] for n in range(1,len(row)+1)] for row in payload]
    return key,words

def numeric_heads(rows,key):
    out=[]
    for row in rows:
        deck=key[:]; word=[]
        for c in row:
            h=deck.index(c); assert h<41; word.append(h); j=(h+33)%83
            deck[h],deck[j]=deck[j],deck[h]; deck=deck[-8:]+deck[:-8]
        out.append(word)
    return out

def main():
    start=time.monotonic(); result=json.loads((HERE/'result.json').read_bytes())
    for name,digest_value in result['hashes'].items(): assert sha(ROOT/name)==digest_value,name
    param=result['parameter']; sources=json.loads((HERE/'controls.json').read_bytes())
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes()); raw=[corpus['full'][n] for n in corpus['names']]
    assert sum(map(len,raw))==1036; payload=[r[1:] for r in raw]
    source_reports=[]
    for i,source in enumerate(sources):
        key,words=input_oracle(payload,850000+i)
        assert key==source['key'] and words==source['inputs']
        assert replay(words,key,param)==source['rows']
        cuts=[4*len(r)//5 for r in source['rows']]
        assert cuts==source['cuts'] and source['train']==[r[:n] for r,n in zip(source['rows'],cuts)]
        assert sum(cuts)==817 and sum(len(r)-n for r,n in zip(source['rows'],cuts))==210
        assert source['train_labels']==len({c for r in source['train'] for c in r})
        assert source['train_heads']==len({h for r,n in zip(words,cuts) for h in r[:n]})
        assert len(graph(source['rows'])[0])==len(graph(payload)[0])
        source_reports.append(dict(case=i,source_key_sha256=digest(key),source_input_sha256=digest(words),
                                   source_rows_sha256=digest(source['rows']),training_sha256=digest(source['train']),train_labels=source['train_labels']))
    reports=[]
    for outcome in result['outcomes']:
        case=outcome['case']; source=sources[case]
        request=json.loads((HERE/f'case{case}_request.json').read_bytes())
        assert set(request)=={'case','rows','parameter'} and request['rows']==source['train'] and request['parameter']==param
        truth=np.load(HERE/f'case{case}_truth.npz')['primal'].astype(float)
        truth_error=check_primal(source['train'],param,truth)
        log=(HERE/f'case{case}.log').read_text()
        assert 'only True or False is allowed' not in log and 'Using default.' not in log
        assert 'Running HiGHS 1.8.0' in log and 'Presolving model' in log
        wrapper=[json.loads(line) for line in (HERE/f'case{case}_resources.jsonl').read_text().splitlines()]
        assert len(wrapper)==outcome['resource_samples']
        # Original parent follows the uv launcher. Keep that limitation explicit.
        native_path=HERE/f'native{case}_resources.jsonl'
        native=[] if not native_path.exists() else [json.loads(line) for line in native_path.read_text().splitlines()]
        watch_path=HERE/f'native{case}_watch.json'; deadline_path=HERE/f'native{case}_deadline.json'
        watch=None if not watch_path.exists() else json.loads(watch_path.read_bytes())
        deadline=None if not deadline_path.exists() else json.loads(deadline_path.read_bytes())
        if watch is not None:
            assert watch['samples']==len(native) and watch['native_pid']==native[0]['pid']
            assert watch['lifetime_peak_rss']==max(r['peak_rss'] for r in native)
        report=dict(case=case,known_truth_residual=truth_error,variables=len(truth),native_samples=len(native),
                    native_peak_rss=None if watch is None else watch['lifetime_peak_rss'],native_stop=None if watch is None else watch['stop_reason'],
                    native_deadline=deadline,original_metrics_follow_launcher=True,independent_known_flow_check_after_start=True)
        rec=outcome.get('native')
        if rec is not None and rec.get('key') is not None:
            archive=np.load(HERE/f'case{case}_primal.npz'); value=archive['primal']; mask=archive['integrality']
            assert len(mask)==len(value) and mask.all()
            assert np.minimum(abs(value),abs(value-1)).max()<1e-6
            error=check_primal(source['train'],param,value)
            assert valid(source['train'],rec['key'],param)
            forecast=replay(source['inputs'],rec['key'],param)
            reserved=sum(a==b for r,s,n in zip(forecast,source['rows'],source['cuts']) for a,b in zip(r[n:],s[n:]))
            headmatch=numeric_heads(source['train'],rec['key'])==[r[:n] for r,n in zip(source['inputs'],source['cuts'])]
            assert reserved==outcome['reserve_matches'] and outcome['exact_key']==(source['key']==rec['key'])
            assert headmatch==outcome['training_heads_equal']
            report.update(key_returned=True,exact_key=outcome['exact_key'],reserve=reserved,training_heads_equal=headmatch,primal_residual=error)
        else:
            assert outcome['reserve_matches'] is None and not outcome['exact_key']
            report['key_returned']=False
        reports.append(report)
    old=(ROOT/'experiments/naugam_binary_flow29/worker.py').read_text()
    expected=old.replace("'time_limit':120","'time_limit':600").replace(
        "    started=time.monotonic(); param=request['parameter']; p=param[0]; mod=model(request['rows'],param)",
        "    print('BUILDING_FULL83_FLOW', {'case':case,'parameter':request['parameter'],'training_cells':sum(map(len,request['rows']))},flush=True)\n    started=time.monotonic(); param=request['parameter']; p=param[0]; mod=model(request['rows'],param)")
    assert (HERE/'worker.py').read_text()==expected
    paths=([HERE/'check.py',HERE/'result.json',ROOT/'experiments/naugam_swap_flow/check.py']+
        list(HERE.glob('native*'))+[HERE/'watch_native.py',HERE/'guard_deadline.py',HERE/'check_known.py',HERE/'known0_audit.json'])
    audit=dict(status='PASS_WITH_OPERATIONAL_DEVIATIONS',source_reports=source_reports,cases=reports,seconds=time.monotonic()-start,
               deviations=['Original memory/external parent handle follows uv launcher; supplemental bound native handle watchers attached without restarting solver.',
                           'Independent full-size known flow check performed after unknown fit began; source truth never supplied to unknown worker.'],
               hashes={str(p.relative_to(ROOT)):sha(p) for p in paths if p.exists() and p.is_file()})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n'); print(audit,flush=True)

if __name__=='__main__': main()
