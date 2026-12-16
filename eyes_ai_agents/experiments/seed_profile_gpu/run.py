import os,subprocess,sys,time
import numpy as np
from common import *
PREP=read(OUT/'preparation.json');CUTS=PREP['training_body_cuts'];MODELS={};BASELINES={}
for mode in MODES:
    model=np.load(OUT/'models'/f'{mode}.npz',allow_pickle=False);meta=read(OUT/'models'/f'{mode}.json');q,p=model['quad_scores'],model['unigrams'];MODELS[mode]=(meta,q,p)
    BASELINES[mode]={part:max(score([[a]*n for n in shape],q,p)['total'] for a in range(meta['size'])) for part,shape in [('training',CUTS),('suffix',[n-c for n,c in zip(PREP['lengths'],CUTS)])]}

def evaluate(fit,source,mode):
    if not fit or fit['status']!='HEURISTIC_CANDIDATE':return dict(recovery_gate=False,reason='NO_COMPLETED_CANDIDATE')
    selected=fit['selected'];key=selected['mapping'];codes=decode(source['raw_rows'],deck(selected['deck_seed'],selected['orientation']))
    decoded=[[key[v] for v in row] for row in codes];prefix=[row[:c] for row,c in zip(decoded,CUTS)];suffix=[row[c:] for row,c in zip(decoded,CUTS)];meta,q,p=MODELS[mode]
    result=dict(training_score=score(prefix,q,p),suffix_score=score(suffix,q,p),constant_baselines=BASELINES[mode],frozen_body_text=dict(zip(NAMES,[''.join(meta['alphabet'][v] for v in row) for row in decoded])),meaning_claim=False)
    assert abs(result['training_score']['total']-selected['training_total'])<1e-6
    if 'plain' in source:
        good=[sum(a==b for row,truth,c in zip(decoded,source['plain'],CUTS) for a,b in zip(row[:c] if part==0 else row[c:],truth[:c] if part==0 else truth[c:])) for part in (0,1)]
        result.update(correct=good,totals=[679,348],recovery_gate=good[0]>=.9*679 and good[1]>=.9*348 and result['suffix_score']['total']>BASELINES[mode]['suffix'],true_seed_orientation_recovered=(selected['deck_seed'],selected['orientation'])==(source['deck_seed'],source['orientation']))
    return result

def execute(mode,name):
    folder=OUT/mode/name;started=time.monotonic();env=os.environ.copy()
    for field in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:env[field]='1'
    process=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8',env=env)
    save(folder/'live_process.json',dict(pid=process.pid,parent_pid=os.getpid(),start=started,parent_deadline=1500));killed=False;kill=None
    print('START',mode,name,'pid',process.pid,flush=True)
    try:stdout,stderr=process.communicate(timeout=1500)
    except subprocess.TimeoutExpired:
        if process.poll() is None:
            killed=True;command=subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],capture_output=True,text=True);kill=dict(exitcode=command.returncode,stdout=command.stdout,stderr=command.stderr)
        stdout,stderr=process.communicate()
    (folder/'stdout.txt').write_text(stdout,encoding='utf-8');(folder/'stderr.txt').write_text(stderr,encoding='utf-8')
    fit=json.loads(stdout) if process.returncode==0 and not killed else None;evaluation=evaluate(fit,read(folder/'source.json'),mode)
    result=dict(mode=mode,case=name,fit=fit,evaluation=evaluation,exitcode=process.returncode,reaped=process.poll() is not None,kill_requested=killed,kill_record=kill,elapsed_seconds=time.monotonic()-started,parent_deadline=1500,
                hashes={f:sha(folder/f) for f in ['input.json','source.json','stdout.txt','stderr.txt','live_process.json','events.jsonl','valid_candidate_indices.npy','rank_table.npy','pool_indices.npy','screen0.npz','screen1.npz','refinement.npz'] if (folder/f).exists()})
    save(folder/'result.json',result);print('DONE',mode,name,'status',fit['status'] if fit else 'PROCESS_FAILURE','correct',evaluation.get('correct'),'seconds',round(result['elapsed_seconds'],3),flush=True)
    return result

def main():
    assert not (OUT/'index.json').exists();pre=read(OUT/'data_preflight.json');assert pre['status']=='PASS_SOURCE_INPUT_ONLY'
    assert pre['preparation_sha256']==sha(OUT/'preparation.json')
    for f,h in pre['code'].items():assert sha(HERE/f)==h
    for name,h in pre['inputs'].items():assert sha(OUT/name/'input.json')==h
    for name,h in pre['sources'].items():assert sha(OUT/name/'source.json')==h
    save(OUT/'bindings.json',dict(data_preflight_sha256=sha(OUT/'data_preflight.json'),run_sha256=sha(HERE/'run.py')))
    results=[execute('en_space',name) for name in ['plant0','plant1']]
    firstpass=all(r['evaluation'].get('recovery_gate',False) for r in results)
    if firstpass:
        for mode in MODES[1:]:
            for name in ['plant0','plant1']:results.append(execute(mode,name))
    modes={mode:dict(admitted=firstpass and len([r for r in results if r['mode']==mode])==2 and all(r['evaluation'].get('recovery_gate',False) for r in results if r['mode']==mode) and all(c['pass_gate'] for c in PREP['modes'][mode]['sanity'])) for mode in MODES}
    for mode in MODES:
        if modes[mode]['admitted']:
            for name in ['actual']+[f'control{i}' for i in range(16)]:results.append(execute(mode,name))
    margins={}
    for mode,info in modes.items():
        if not info['admitted']:continue
        lookup={r['case']:r['evaluation'] for r in results if r['mode']==mode};a=lookup['actual'];controls=[lookup[f'control{i}'] for i in range(16)]
        info.update(actual_suffix=a['suffix_score']['per_character'],controls_at_least_actual=sum(c['suffix_score']['total']>=a['suffix_score']['total'] for c in controls),control_suffix_range=[min(c['suffix_score']['per_character'] for c in controls),max(c['suffix_score']['per_character'] for c in controls)])
        for name,e in lookup.items():
            if not name.startswith('plant'):margins.setdefault(name,[]).append((e['suffix_score']['total']-BASELINES[mode]['suffix'])/348)
    performed=[r['mode']+'/'+r['case'] for r in results];jobs=[m+'/'+n for m in MODES for n in ['plant0','plant1','actual']+[f'control{i}' for i in range(16)]]
    save(OUT/'index.json',dict(experiment='N113',bindings_sha256=sha(OUT/'bindings.json'),first_stage_passed=firstpass,modes=modes,performed=performed,unrun=[n for n in jobs if n not in performed],performed_fits=len(results),result_hashes={n:sha(OUT/n/'result.json') for n in performed},max_suffix_margin_over_admitted_modes={n:max(v) for n,v in margins.items()},meaning_claim=False,solution_claim=False))
    print('N113 terminal',len(results),'fits; first stage',firstpass,flush=True)
if __name__=='__main__':main()
