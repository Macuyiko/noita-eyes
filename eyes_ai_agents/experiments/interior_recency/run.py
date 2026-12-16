"""N79 eight fresh unknown-key recovery tests, no actual Noita fitting."""
import hashlib
import json
import random
import re
import subprocess
import sys
import time
from pathlib import Path
import mechanics

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
LENGTHS=[99,103,118,102,137,124,119,120,114]


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(role,i):return int.from_bytes(hashlib.sha256(f'N79|20261030|{role}|{i}'.encode()).digest()[:8],'big')


def encrypt(deck,k,mapping,plain):
    d=list(deck);out=[];slots=[]
    for x in plain:
        i=mapping[x];c=d.pop(i);d.insert(k,c);out.append(c);slots.append(i)
    return out,slots


def plant(i,text):
    rng=random.Random(seed('plant',i))
    k=rng.randrange(1,82);deck=rng.sample(range(83),83)
    active=[0,82]+rng.sample([p for p in range(1,82) if p!=k],24)
    mapping=rng.sample(active,26)
    if i<4:plain=[rng.randrange(26) for _ in range(1036)];offset=None
    else:
        offset=160000+12000*(i-4)
        plain=[ord(c)-97 for c in text[offset:offset+1036]]
        assert len(plain)==1036
    rows=[];plains=[];slots=[];at=0
    for n in LENGTHS:
        p=plain[at:at+n];at+=n
        raw,s=encrypt(deck,k,mapping,p)
        exact=mechanics.literal(deck,k,raw)
        assert exact and exact[0]==s and mechanics.compact(deck,k,raw,exact[1])==s
        rows.append(raw);plains.append(p);slots.append(s)
    key={'deck':deck,'depth':k,'letter_slots':mapping,'active':sorted(active)}
    return {'index':i,'kind':'IID' if i<4 else 'Frankenstein','source_offset':offset,
            'key':key,'key_sha256':digest(key),'rows':rows,'plain':plains,'slots':slots,'raw_sha256':digest(rows)}


def execute(case,folder):
    payload={'rows':[row[:2*len(row)//3] for row in case['rows']], 'n':83,'cap':26,
             'seed':seed('fit',case['index'])&0x7fffffff,'wall':60,'deterministic':30}
    input_path=folder/'input.json';events=folder/'events.jsonl'
    with input_path.open('x',encoding='utf-8') as f:json.dump(payload,f,sort_keys=True,separators=(',',':'))
    start=time.monotonic()
    process=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(input_path),str(events)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8')
    killed=False
    try:stdout,stderr=process.communicate(timeout=180)
    except subprocess.TimeoutExpired:
        killed=True;process.kill();stdout,stderr=process.communicate()
    elapsed=time.monotonic()-start
    (folder/'stdout.txt').write_text(stdout,encoding='utf-8')
    (folder/'stderr.txt').write_text(stderr,encoding='utf-8')
    record={'process_elapsed':elapsed,'parent_deadline':180,'kill_requested':killed,'reaped':process.poll() is not None,
            'exitcode':process.returncode,'input_sha256':sha(input_path),'stdout_sha256':sha(folder/'stdout.txt'),
            'stderr_sha256':sha(folder/'stderr.txt'),'events_sha256':sha(events) if events.exists() else None,
            'fit':None,'gate':False,'diagnosis':None}
    if killed:record['diagnosis']='UNKNOWN_PARENT_TIMEOUT'
    elif process.returncode:record['diagnosis']='WORKER_ERROR'
    else:
        fit=json.loads(stdout);record['fit']=fit
        assert fit['input_sha256']==record['input_sha256']
        key=fit['key']
        if not key:record['diagnosis']='UNKNOWN_NATIVE' if fit['status']=='UNKNOWN' else 'UNVERIFIED_'+fit['status']
        else:
            truth=case['key'];mirror=truth['depth']>41
            expected_deck=truth['deck'][::-1] if mirror else truth['deck']
            expected_depth=82-truth['depth'] if mirror else truth['depth']
            exact_key=key['deck']==expected_deck and key['depth']==expected_depth
            support=set(key['active']);prefix_good=True;suffix_good=0;suffix_total=0;slot_exact=0;prefix_total=0
            for raw,truth_slots,solver_slots in zip(case['rows'],case['slots'],key['prefix_slots']):
                physical=mechanics.literal(key['deck'],key['depth'],raw)
                if physical is None:prefix_good=False;continue
                slots=physical[0];cut=2*len(raw)//3
                prefix_good &= slots[:cut]==solver_slots and set(slots[:cut])<=support
                expected_slots=[82-p if mirror else p for p in truth_slots]
                slot_exact+=sum(a==b for a,b in zip(slots[:cut],expected_slots[:cut]));prefix_total+=cut
                suffix_good+=sum(p in support for p in slots[cut:]);suffix_total+=len(raw)-cut
            record['evaluation']={'exact_key_mod_reflection':exact_key,'prefix_replay':prefix_good,
                                  'prefix_slots_exact':slot_exact,'prefix_total':prefix_total,
                                  'suffix_membership':suffix_good,'suffix_total':suffix_total}
            record['gate']=bool(exact_key and prefix_good and slot_exact==688 and suffix_good>=0.9*348)
            record['diagnosis']='PASS' if record['gate'] else 'WRONG_OR_NONPREDICTIVE_KEY'
    return record


def main():
    out=HERE/'results';out.mkdir(exist_ok=True)
    assert not (out/'index.json').exists()
    preflight=json.loads((out/'preflight.json').read_text())
    assert len(preflight['cases'])==32
    corpus=ROOT/'data/corpus.json'
    assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_text())['full']
    assert list(map(len,raw.values()))==LENGTHS and sum(map(len,raw.values()))==1036
    source=ROOT/'experiments/reserve_plaintext/resources/frankenstein.txt'
    assert sha(source)=='2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42'
    text=''.join(re.findall('[a-z]',source.read_text(encoding='utf-8').lower()))
    cases=[plant(i,text) for i in range(8)]
    assert len({c['key_sha256'] for c in cases})==8
    for c in cases:
        folder=out/f'plant_{c["index"]}';folder.mkdir()
        with (folder/'truth.json').open('x',encoding='utf-8') as f:json.dump(c,f,separators=(',',':'))
        prefix=[r[:2*len(r)//3] for r in c['rows']]
        coverage=len(set(x for r in prefix for x in r))
        if coverage!=83:
            result={'gate':False,'diagnosis':'UNKNOWN_COVERAGE','prefix_coverage':coverage,'fit':None,'process_launched':False}
        else:
            result=execute(c,folder);result['prefix_coverage']=coverage;result['process_launched']=True
        with (folder/'result.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
        c['result_sha256']=sha(folder/'result.json')
        print('PLANT',c['index'],c['kind'],result['diagnosis'],'coverage',coverage,'elapsed',result.get('process_elapsed'),flush=True)
    # All-eight admission is frozen; paired controls only after every gate passes.
    admission=all(json.loads((out/f'plant_{i}'/'result.json').read_text())['gate'] for i in range(8))
    index={'experiment':'N79','corpus_sha256':sha(corpus),'corpus_cells':1036,'actual_target_fits':0,
           'admitted':admission,'positive_count':8,'source_sha256':sha(source),'normalized_source_sha256':digest(text),
           'input_key_hashes':[{'index':c['index'],'key':c['key_sha256'],'raw':c['raw_sha256'],'result':c['result_sha256']} for c in cases],
           'code_hashes':{p:sha(HERE/p) for p in ['PROTOCOL.md','THEOREM.md','mechanics.py','model.py','worker.py','run.py','native_preflight.py']},
           'preflight_sha256':sha(out/'preflight.json'),'paired_control_fits':0,'solution_claim':False}
    with (out/'index.json').open('x',encoding='utf-8') as f:json.dump(index,f,indent=2)
    if admission:
        print('ALL8 PASS. Paired controls require completion under this protocol before a target stage.',flush=True)
    else:print('RECOVERY GATE FAILED; zero target/control fits.',flush=True)


if __name__=='__main__':main()
