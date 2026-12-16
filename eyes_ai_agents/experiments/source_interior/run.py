"""One source-policy attempt; fair two-recipe opportunities for conditional controls."""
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
OLDER=HERE.parent/'interior_actual_probe'
ALIGN=[[2,39,2,74,32],[6,57,8,58,33],[6,68,7,71,34]]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def evaluate(fit,raw,variant):
    if not fit or not fit['key']:return {'lead':False,'reason':'NO_CANDIDATE'}
    key=fit['key'];ncap=30 if variant=='body30' else 26
    assert sorted(key['deck'])==list(range(83)) and len(set(key['active']))<=ncap
    if variant=='full26':assert key['depth'] not in key['active']
    values=[];suffix=0
    for full,returned in zip(raw.values(),key['prefix_slots']):
        row=full[1:] if variant=='body30' else full
        deck=list(key['deck']);positions=[]
        for c in row:
            q=deck.index(c);positions.append(q);deck.pop(q);deck.insert(key['depth'],c)
        assert positions[:-10]==returned and set(returned)<=set(key['active'])
        suffix+=sum(q in key['active'] for q in positions[-10:]);values.append(positions)
    if variant=='full26':assert all(values[a][s:s+n]==values[b][t:t+n] for a,s,b,t,n in ALIGN)
    return {'lead':suffix>=81,'prefix_replay':True,'training_cells':937 if variant=='body30' else 946,
            'suffix_allowed_membership':suffix,'suffix_cells':90,'full_view_slot_rows':values,
            'full_view_frozen_support':all(q in key['active'] for row in values for q in row),
            'first_identity_selected':variant=='body30' and all(row[0]==key['depth'] for row in values),
            'meaning_claim':False,'excluded_first_symbol_function_established':False}


def execute(name,raw,variant,seed):
    folder=HERE/'results'/name;folder.mkdir()
    offset=1 if variant=='body30' else 0
    payload={'rows':[row[offset:-10] for row in raw.values()],'n':83,'cap':30 if offset else 26,
             'seed':seed,'wall':1200,'deterministic':1000,'workers':4,'alignments':[] if offset else ALIGN}
    with (folder/'input.json').open('x',encoding='utf-8') as f:json.dump(payload,f,sort_keys=True,separators=(',',':'))
    worker=HERE/'worker.py' if offset else OLDER/'worker.py'
    start=time.monotonic();process=subprocess.Popen([sys.executable,'-X','utf8','-B',str(worker),str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8')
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
    fit=json.loads(stdout) if not killed and process.returncode==0 else None
    evaluation=evaluate(fit,raw,variant)
    report={'name':name,'variant':variant,'fit':fit,'evaluation':evaluation,'elapsed':elapsed,
            'parent_deadline':1320,'reaped':process.poll() is not None,'exitcode':process.returncode,
            'kill_requested':killed,'kill_record':kill_record,'capability_validated':False,'exclusion_claim':False,
            'hashes':{p:sha(folder/p) for p in ['input.json','events.jsonl','progress.log','stdout.txt','stderr.txt'] if (folder/p).exists()}}
    with (folder/'result.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print(name,fit['status'] if fit else 'UNKNOWN_OR_ERROR','lead',evaluation['lead'],'elapsed',elapsed,flush=True)
    return report


def control(c,fit_seed):
    a=execute(f'control_{c["index"]}_full26',c['raw'],'full26',fit_seed)
    b=None if a['evaluation']['lead'] else execute(f'control_{c["index"]}_body30',c['raw'],'body30',fit_seed)
    return {'index':c['index'],'first_lead':'full26' if a['evaluation']['lead'] else 'body30' if b['evaluation']['lead'] else None,
            'attempts':1 if b is None else 2}


def main():
    out=HERE/'results';assert not (out/'index.json').exists()
    views=json.loads((out/'views.json').read_text());pre=json.loads((out/'preflight.json').read_text())
    assert views['status']=='PASS' and len(pre['cases'])==32
    raw=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,raw.values()))==1036
    prep=json.loads((OLDER/'results/preparation.json').read_text());assert sha(OLDER/'results/preparation.json')==views['preparation_sha256']
    previous=json.loads((OLDER/'results/index.json').read_text());assert not previous['target_lead']
    bindings={'current':{p:sha(HERE/p) for p in ['PROTOCOL.md','model.py','make_model.py','model_derivation.json','preflight.py','check_views.py','worker.py','run.py']},
              'prior':{str(p.relative_to(ROOT)):sha(p) for p in [OLDER/'worker.py',OLDER/'results/index.json',OLDER/'results/preparation.json',HERE.parent/'interior_recency/model.py',HERE.parent/'aligned_interior/engine.py']},
              'preflight_sha256':sha(out/'preflight.json'),'views_sha256':sha(out/'views.json'),
              'corpus_sha256':sha(ROOT/'data/corpus.json')}
    with (out/'bindings.json').open('x',encoding='utf-8') as f:json.dump(bindings,f,indent=2)
    actual=execute('actual_body30',raw,'body30',prep['fit_seed']);controls=[]
    if actual['evaluation']['lead']:
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            controls=list(pool.map(lambda c:control(c,prep['fit_seed']),prep['controls']))
    index={'experiment':'N83','target_status':actual['fit']['status'] if actual['fit'] else 'UNKNOWN_OR_ERROR',
           'target_lead':actual['evaluation']['lead'],'actual_fits':1,'control_datasets':len(controls),
           'control_attempts':sum(c['attempts'] for c in controls),'control_selection':controls,
           'solution_claim':False,'excluded_first_symbol_function_established':False,'capability_validated':False,
           'bindings_sha256':sha(out/'bindings.json'),'actual_result_sha256':sha(out/'actual_body30/result.json'),
           'control_result_hashes':{p.parent.name:sha(p) for p in out.glob('control_*/result.json')}}
    with (out/'index.json').open('x',encoding='utf-8') as f:json.dump(index,f,indent=2)
    print('N83 terminal; source-policy lead',index['target_lead'],'no plaintext/exclusion claimed.',flush=True)


if __name__=='__main__':main()
