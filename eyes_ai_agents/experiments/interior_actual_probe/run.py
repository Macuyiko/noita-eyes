"""One actual exploratory probe, with conditional equally budgeted controls."""
import concurrent.futures
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ALIGN=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34)]


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def evaluate(fit,raw):
    if not fit or not fit['key']:return {'lead':False,'reason':'NO_CANDIDATE'}
    key=fit['key'];deck=key['deck'];depth=key['depth'];support=set(key['active'])
    assert sorted(deck)==list(range(83)) and len(support)<=26 and depth not in support
    decoded=[];suffix=0;correct=True
    for row,returned in zip(raw.values(),key['prefix_slots']):
        d=list(deck);slots=[]
        for c in row:
            i=d.index(c);slots.append(i);d.pop(i);d.insert(depth,c)
        assert slots[:-10]==returned and set(returned)<=support
        suffix+=sum(p in support for p in slots[-10:]);decoded.append(slots)
    assert all(decoded[a][s:s+n]==decoded[b][t:t+n] for a,s,b,t,n in ALIGN)
    return {'lead':suffix>=81,'prefix_replay':True,'hypothesis_equalities':99,
            'training_cells':946,'suffix_allowed_membership':suffix,'suffix_cells':90,
            'full_frozen_support':all(p in support for row in decoded for p in row),
            'full_slot_rows':decoded,'key_sha256':hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
            'meaning_claim':False}


def execute(name,raw,fit_seed):
    folder=HERE/'results'/name;folder.mkdir()
    data={'rows':[r[:-10] for r in raw.values()],'n':83,'cap':26,'seed':fit_seed,
          'wall':1200,'deterministic':1000,'workers':4,'alignments':ALIGN}
    with (folder/'input.json').open('x',encoding='utf-8') as f:json.dump(data,f,sort_keys=True,separators=(',',':'))
    start=time.monotonic()
    process=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8')
    with (folder/'live_process.json').open('x',encoding='utf-8') as f:json.dump({'pid':process.pid,'parent_pid':os.getpid(),'deadline':1320,'monotonic_start':start},f)
    killed=False;kill_record=None
    try:stdout,stderr=process.communicate(timeout=1320)
    except subprocess.TimeoutExpired:
        if process.poll() is None:
            killed=True
            if os.name=='nt':
                kill=subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],capture_output=True,text=True)
                kill_record={'exitcode':kill.returncode,'stdout':kill.stdout,'stderr':kill.stderr}
            else:process.kill()
        stdout,stderr=process.communicate()
    elapsed=time.monotonic()-start
    (folder/'stdout.txt').write_text(stdout,encoding='utf-8');(folder/'stderr.txt').write_text(stderr,encoding='utf-8')
    fit=json.loads(stdout) if process.returncode==0 and not killed else None
    evaluation=evaluate(fit,raw)
    report={'name':name,'fit':fit,'evaluation':evaluation,'elapsed':elapsed,'parent_deadline':1320,
            'reaped':process.poll() is not None,'kill_requested':killed,'kill_record':kill_record,'exitcode':process.returncode,
            'negative_claim':False,'capability_validated':False,
            'hashes':{p:sha(folder/p) for p in ['input.json','events.jsonl','progress.log','stdout.txt','stderr.txt'] if (folder/p).exists()}}
    with (folder/'result.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print(name,fit['status'] if fit else 'UNKNOWN_OR_ERROR','lead',evaluation['lead'],'elapsed',elapsed,flush=True)
    return report


def main():
    out=HERE/'results'
    assert not (out/'index.json').exists()
    prep=json.loads((out/'preparation.json').read_text());audit=json.loads((out/'preparation_audit.json').read_text())
    assert audit['status']=='PASS' and audit['preparation_sha256']==sha(out/'preparation.json')
    assert sha(ROOT/'data/corpus.json')==prep['corpus_sha256']
    raw=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,raw.values()))==1036
    n79=json.loads((ROOT/'experiments/interior_recency/results/index.json').read_text())
    assert sha(ROOT/'experiments/interior_recency/model.py')==n79['code_hashes']['model.py']
    n81=json.loads((ROOT/'experiments/aligned_interior/results/bindings.json').read_text())
    assert sha(ROOT/'experiments/aligned_interior/engine.py')==n81['current']['engine.py']
    bindings={'current':{p:sha(HERE/p) for p in ['PROTOCOL.md','prepare.py','check_preparation.py','worker.py','run.py']},
              'prior':{p:sha(ROOT/p) for p in ['experiments/interior_recency/model.py','experiments/aligned_interior/engine.py','experiments/aligned_interior/results/index.json']},
              'preparation_sha256':sha(out/'preparation.json'),'preparation_audit_sha256':sha(out/'preparation_audit.json')}
    with (out/'bindings.json').open('x',encoding='utf-8') as f:json.dump(bindings,f,indent=2)
    target=execute('actual',raw,prep['fit_seed'])
    controls=[]
    if target['evaluation']['lead']:
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            controls=list(pool.map(lambda c:execute(f'control_{c["index"]}',c['raw'],prep['fit_seed']),prep['controls']))
    index={'experiment':'N82','target_status':target['fit']['status'] if target['fit'] else 'UNKNOWN_OR_ERROR',
           'target_lead':target['evaluation']['lead'],'actual_fits':1,'control_fits':len(controls),
           'capability_validated':False,'solution_claim':False,'historical_key_claim':False,
           'bindings_sha256':sha(out/'bindings.json'),'target_result_sha256':sha(out/'actual/result.json'),
           'control_result_hashes':{str(i):sha(out/f'control_{i}/result.json') for i in range(len(controls))}}
    with (out/'index.json').open('x',encoding='utf-8') as f:json.dump(index,f,indent=2)
    print('N82 terminal; no meaning or exclusion claimed; target lead',index['target_lead'],'control fits',len(controls),flush=True)


if __name__=='__main__':main()
