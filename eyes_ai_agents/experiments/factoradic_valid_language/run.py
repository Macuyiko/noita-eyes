import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import numpy as np
import numerical as N

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';MODES=['en_space','en_letters','fi_space','fi_letters']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
PREP=read(OUT/'preparation.json');CUTS=PREP['training_body_cuts'];NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];MODELS={};BASELINES={}
for mode in MODES:
    values=np.load(OUT/'models'/f'{mode}.npz',allow_pickle=False);meta=read(OUT/'models'/f'{mode}.json');MODELS[mode]=(meta,values['quad_scores'],values['unigrams'])
    q,p=values['quad_scores'],values['unigrams'];lengths=PREP['lengths']
    BASELINES[mode]={part:max(N.score([[a]*length for length in shape],q,p)['total'] for a in range(meta['size'])) for part,shape in [('training',CUTS),('suffix',[n-c for n,c in zip(lengths,CUTS)])]}

def evaluate(fit,source,mode):
    if not fit or fit['status']!='HEURISTIC_CANDIDATE':return dict(recovery_gate=False,reason='NO_COMPLETED_CANDIDATE')
    meta,q,p=MODELS[mode];key=fit['mapping'];classes=source['classes'];decoded=[[key[v] for v in row] for row in classes];prefix=[row[:c] for row,c in zip(decoded,CUTS)];suffix=[row[c:] for row,c in zip(decoded,CUTS)]
    result=dict(training_score=N.score(prefix,q,p),suffix_score=N.score(suffix,q,p),constant_baselines=BASELINES[mode],
        frozen_body_text={name:''.join(meta['alphabet'][v] for v in row) for name,row in zip(NAMES,decoded)},
        training_text={name:''.join(meta['alphabet'][v] for v in row) for name,row in zip(NAMES,prefix)},suffix_text={name:''.join(meta['alphabet'][v] for v in row) for name,row in zip(NAMES,suffix)},
        source_key_available='plain' in source,meaning_claim=False)
    if 'plain' in source:
        correct=[0,0];counts=[0,0]
        for row,want,c in zip(decoded,source['plain'],CUTS):
            correct[0]+=sum(a==b for a,b in zip(row[:c],want[:c]));correct[1]+=sum(a==b for a,b in zip(row[c:],want[c:]));counts[0]+=c;counts[1]+=len(row)-c
        result.update(correct=correct,totals=counts,recovery_gate=all(a>=.9*b for a,b in zip(correct,counts)) and result['suffix_score']['total']>BASELINES[mode]['suffix'])
    return result

def execute(task):
    mode,name=task;folder=OUT/mode/name;started=time.monotonic();env=os.environ.copy()
    for field in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS']:env[field]='1'
    p=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8',env=env)
    save(folder/'live_process.json',dict(pid=p.pid,parent_pid=os.getpid(),deadline=660,start=started));killed=False;kill=None
    try:stdout,stderr=p.communicate(timeout=660)
    except subprocess.TimeoutExpired:
        if p.poll() is None:
            killed=True;r=subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True,text=True);kill=dict(exitcode=r.returncode,stdout=r.stdout,stderr=r.stderr)
        stdout,stderr=p.communicate()
    (folder/'stdout.txt').write_text(stdout,encoding='utf-8');(folder/'stderr.txt').write_text(stderr,encoding='utf-8')
    fit=json.loads(stdout) if p.returncode==0 and not killed else None
    result=dict(mode=mode,case=name,fit=fit,evaluation=evaluate(fit,read(folder/'source.json'),mode),elapsed=time.monotonic()-started,exitcode=p.returncode,reaped=p.poll() is not None,
        parent_deadline=660,kill_requested=killed,kill_record=kill,hashes={f:sha(folder/f) for f in ['input.json','source.json','stdout.txt','stderr.txt','live_process.json','events.jsonl'] if (folder/f).exists()})
    save(folder/'result.json',result);e=result['evaluation'];print(mode,name,'done','accuracy',e.get('correct'),'suffix',round(e['suffix_score']['per_character'],4) if 'suffix_score' in e else None,flush=True);return result

def main():
    assert not (OUT/'index.json').exists();pre=read(OUT/'preflight.json');assert pre['status']=='PASS' and sha(OUT/'preparation.json')==pre['preparation_sha256']
    for f,h in PREP['hashes'].items():assert sha(HERE/f)==h
    for f,h in pre['hashes'].items():assert sha(HERE/f)==h
    jobs=[(mode,name) for mode in MODES for name in ['plant0','plant1','actual']+[f'control{i}' for i in range(16)] if (OUT/mode/name/'input.json').exists()]
    save(OUT/'bindings.json',dict(code={f:sha(HERE/f) for f in ['PROTOCOL.md','bootstrap.py','derivation.json','common.py','core.py','structure.py','numerical.py','worker.py','prepare.py','preflight.py','run.py']},
        preparation_sha256=sha(OUT/'preparation.json'),preflight_sha256=sha(OUT/'preflight.json'),inputs={m+'/'+n:sha(OUT/m/n/'input.json') for m,n in jobs},
        sources={m+'/'+n:sha(OUT/m/n/'source.json') for m,n in jobs},models={f:sha(OUT/'models'/f) for f in os.listdir(OUT/'models')}))
    calibration=[(m,n) for m,n in jobs if n.startswith('plant') and all(s['pass_gate'] for s in PREP['modes'][m]['sanity'])]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(execute,calibration))
    modes={}
    for mode in MODES:
        entries=[r for r in results if r['mode']==mode];modes[mode]=dict(admitted=len(entries)==2 and all(r['evaluation'].get('recovery_gate',False) for r in entries) and all(s['pass_gate'] for s in PREP['modes'][mode]['sanity']))
    tasks=[(m,n) for m,n in jobs if not n.startswith('plant') and modes[m]['admitted']]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results+=list(pool.map(execute,tasks))
    lookup={(r['mode'],r['case']):r for r in results};margins={}
    for mode,info in modes.items():
        if not info['admitted']:continue
        actual=lookup[mode,'actual']['evaluation'];controls=[lookup[mode,f'control{i}']['evaluation'] for i in range(16)]
        info.update(actual_suffix=actual['suffix_score']['per_character'],controls_at_least_actual=sum(e['suffix_score']['total']>=actual['suffix_score']['total'] for e in controls),
            best_constant_suffix=BASELINES[mode]['suffix']/348,control_suffix_range=[min(e['suffix_score']['per_character'] for e in controls),max(e['suffix_score']['per_character'] for e in controls)])
        for name in ['actual']+[f'control{i}' for i in range(16)]:
            e=lookup[mode,name]['evaluation'];margins.setdefault(name,[]).append((e['suffix_score']['total']-BASELINES[mode]['suffix'])/348)
    max_margins={name:max(values) for name,values in margins.items()}
    save(OUT/'index.json',dict(experiment='N102',modes=modes,performed_fits=len(results),budget_per_fit=dict(restarts=8,proposals_each=500000),
        result_hashes={r['mode']+'/'+r['case']:sha(OUT/r['mode']/r['case']/'result.json') for r in results},bindings_sha256=sha(OUT/'bindings.json'),
        max_suffix_margin_over_admitted_modes=max_margins,meaning_claim=False,solution_claim=False,run_status='finished;independent audit pending'))
    print('N102terminal',modes,'fits',len(results),flush=True)
if __name__=='__main__':main()
