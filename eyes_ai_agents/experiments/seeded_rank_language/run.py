import concurrent.futures
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import numpy as np
from common import score
from prepare import MODES,read,save,sha,decode,deck
HERE=Path(__file__).resolve().parent;OUT=HERE/'results';PREP=read(OUT/'preparation.json');CUTS=PREP['training_body_cuts'];NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];MODELS={};BASELINES={}
for mode in MODES:
    values=np.load(OUT/'models'/f'{mode}.npz',allow_pickle=False);meta=read(OUT/'models'/f'{mode}.json');q,p=values['quad_scores'],values['unigrams'];MODELS[mode]=(meta,q,p);BASELINES[mode]={part:max(score([[a]*n for n in shape],q,p)['total'] for a in range(meta['size'])) for part,shape in [('training',CUTS),('suffix',[n-c for n,c in zip(PREP['lengths'],CUTS)])]}
def evaluate(fit,source,mode):
    if not fit or fit['status']!='HEURISTIC_CANDIDATE':return dict(recovery_gate=False,reason='NO_COMPLETED_CANDIDATE')
    selected=fit['selected'];key=selected['mapping'];classes=decode(source['raw_rows'],deck(selected['deck_seed'],selected['orientation']));decoded=[[key[v] for v in row] for row in classes];prefix=[row[:c] for row,c in zip(decoded,CUTS)];suffix=[row[c:] for row,c in zip(decoded,CUTS)];meta,q,p=MODELS[mode]
    e=dict(training_score=score(prefix,q,p),suffix_score=score(suffix,q,p),constant_baselines=BASELINES[mode],frozen_body_text=dict(zip(NAMES,[''.join(meta['alphabet'][v] for v in row) for row in decoded])),training_text=dict(zip(NAMES,[''.join(meta['alphabet'][v] for v in row) for row in prefix])),suffix_text=dict(zip(NAMES,[''.join(meta['alphabet'][v] for v in row) for row in suffix])),meaning_claim=False)
    if 'plain' in source:
        a=sum(a==b for row,truth,c in zip(decoded,source['plain'],CUTS) for a,b in zip(row[:c],truth[:c]));b=sum(a==b for row,truth,c in zip(decoded,source['plain'],CUTS) for a,b in zip(row[c:],truth[c:]));e.update(correct=[a,b],totals=[679,348],recovery_gate=a>=.9*679 and b>=.9*348 and e['suffix_score']['total']>BASELINES[mode]['suffix'],true_seed_orientation_recovered=(selected['deck_seed'],selected['orientation'])==(source['deck_seed'],source['orientation']))
    return e
def execute(task):
    mode,name=task;folder=OUT/mode/name;started=time.monotonic();env=os.environ.copy()
    for field in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS']:env[field]='1'
    p=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8',env=env);save(folder/'live_process.json',dict(pid=p.pid,parent_pid=os.getpid(),start=started,parent_deadline=660));killed=False;kill=None
    try:stdout,stderr=p.communicate(timeout=660)
    except subprocess.TimeoutExpired:
        if p.poll() is None:
            killed=True;k=subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True,text=True);kill=dict(exitcode=k.returncode,stdout=k.stdout,stderr=k.stderr)
        stdout,stderr=p.communicate()
    (folder/'stdout.txt').write_text(stdout,encoding='utf-8');(folder/'stderr.txt').write_text(stderr,encoding='utf-8');fit=json.loads(stdout) if p.returncode==0 and not killed else None;e=evaluate(fit,read(folder/'source.json'),mode);r=dict(mode=mode,case=name,fit=fit,evaluation=e,exitcode=p.returncode,reaped=p.poll() is not None,kill_requested=killed,kill_record=kill,elapsed_seconds=time.monotonic()-started,parent_deadline=660,hashes={f:sha(folder/f) for f in ['input.json','source.json','stdout.txt','stderr.txt','live_process.json','events.jsonl','valid_candidate_indices.npy'] if (folder/f).exists()});save(folder/'result.json',r);print(mode,name,'done',fit['status'] if fit else 'PROCESS_FAILURE','accuracy',e.get('correct'),'seed',fit['selected']['deck_seed'] if fit and 'selected' in fit else None,'seconds',round(r['elapsed_seconds'],3),flush=True);return r
def main():
    assert not (OUT/'index.json').exists();pre=read(OUT/'preflight.json');assert pre['status']=='PASS' and pre['preparation_sha256']==sha(OUT/'preparation.json')
    for src,key in [(PREP,'hashes'),(pre,'code')]:
        for f,h in src[key].items():assert sha(HERE/f)==h
    jobs=[(m,n) for m in MODES for n in ['plant0','plant1','actual']+[f'control{i}' for i in range(16)]];save(OUT/'bindings.json',dict(preparation_sha256=sha(OUT/'preparation.json'),preflight_sha256=sha(OUT/'preflight.json'),code={f:sha(HERE/f) for f in ['PROTOCOL.md','SCAN_AUDIT.md','codec.py','codec_preflight.py','bootstrap.py','derivation.json','primitives.py','common.py','numerical.py','worker.py','prepare.py','preflight.py','run.py']},inputs={m+'/'+n:sha(OUT/m/n/'input.json') for m,n in jobs},sources={m+'/'+n:sha(OUT/m/n/'source.json') for m,n in jobs},models={f:sha(OUT/'models'/f) for f in os.listdir(OUT/'models')},positions_sha256=sha(OUT/'seed_positions.npy')))
    first=[('en_space','plant0'),('en_space','plant1')]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(execute,first))
    firstpass=all(r['evaluation'].get('recovery_gate',False) for r in results)
    if firstpass:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results+=list(pool.map(execute,[(m,n) for m,n in jobs if n.startswith('plant') and (m,n) not in first]))
    modes={}
    for mode in MODES:
        entries=[r for r in results if r['mode']==mode];modes[mode]=dict(admitted=len(entries)==2 and all(r['evaluation'].get('recovery_gate',False) for r in entries) and all(v['pass_gate'] for v in PREP['modes'][mode]['sanity']))
    tasks=[(m,n) for m,n in jobs if not n.startswith('plant') and modes[m]['admitted']]
    if tasks:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results+=list(pool.map(execute,tasks))
    lookup={(r['mode'],r['case']):r for r in results};margins={}
    for mode,info in modes.items():
        if not info['admitted']:continue
        a=lookup[mode,'actual']['evaluation'];controls=[lookup[mode,f'control{i}']['evaluation'] for i in range(16)];info.update(actual_suffix=a['suffix_score']['per_character'],controls_at_least_actual=sum(v['suffix_score']['total']>=a['suffix_score']['total'] for v in controls),best_constant_suffix=BASELINES[mode]['suffix']/348,control_suffix_range=[min(v['suffix_score']['per_character'] for v in controls),max(v['suffix_score']['per_character'] for v in controls)])
        for name in ['actual']+[f'control{i}' for i in range(16)]:
            e=lookup[mode,name]['evaluation'];margins.setdefault(name,[]).append((e['suffix_score']['total']-BASELINES[mode]['suffix'])/348)
    performed=[r['mode']+'/'+r['case'] for r in results];save(OUT/'index.json',dict(experiment='N111',bindings_sha256=sha(OUT/'bindings.json'),first_stage_passed=firstpass,modes=modes,performed=performed,unrun=[m+'/'+n for m,n in jobs if m+'/'+n not in performed],performed_fits=len(results),result_hashes={name:sha(OUT/name/'result.json') for name in performed},max_suffix_margin_over_admitted_modes={n:max(v) for n,v in margins.items()},meaning_claim=False,solution_claim=False));print('N111 terminal',len(results),'fits; first stage',firstpass,'modes',modes,flush=True)
if __name__=='__main__':main()
