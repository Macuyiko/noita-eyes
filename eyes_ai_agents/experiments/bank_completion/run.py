"""Eight matched partial-information fits, all original outcomes preserved."""
import concurrent.futures
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path
import inputs

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def evaluate(fit,c,mode):
    if not fit or not fit['key']:return {'completion_gate':False,'reason':'NO_CANDIDATE'}
    key=fit['key'];truth=c['truth']['key']
    assert sorted(key['deck'])==list(range(83)) and len(set(key['active']))<=26 and key['depth'] not in key['active']
    assert key['deck'][key['depth']]==c['H']
    if mode=='HB':assert set(key['deck'][:key['depth']])==set(c['left'])
    actual=[];prefix_ok=True;suffix=0;total_suffix=0;correct=[0,0];suffix_correct=[0,0]
    for row,real_slots,prefix,returned in zip(c['rows'],c['truth']['slots'],c['prefixes'],key['prefix_slots']):
        d=list(key['deck']);selected=[]
        for ch in row:
            p=d.index(ch);selected.append(p);d.pop(p);d.insert(key['depth'],ch)
        actual.append(selected);cut=len(prefix)
        prefix_ok &= selected[:cut]==returned and set(returned)<=set(key['active'])
        suffix+=sum(p in key['active'] for p in selected[cut:]);total_suffix+=len(row)-cut
        for g in [0,1]:
            want=[82-p if g else p for p in real_slots]
            correct[g]+=sum(a==b for a,b in zip(selected[:cut],want[:cut]))
            suffix_correct[g]+=sum(a==b for a,b in zip(selected[cut:],want[cut:]))
    equal=all(actual[a][s:s+n]==actual[b][t:t+n] for a,s,b,t,n in c['alignments'])
    exact=(key['deck']==truth['deck'] and key['depth']==truth['depth']) or (key['deck']==truth['deck'][::-1] and key['depth']==82-truth['depth'])
    total=sum(map(len,c['prefixes']))
    return {'completion_gate':bool(exact and prefix_ok and equal and max(correct)==total and suffix>=.9*total_suffix),
            'exact_order_depth_mod_reflection':exact,'prefix_replay':bool(prefix_ok),'selector_equalities':bool(equal),
            'prefix_slot_correct_by_gauge':correct,'prefix_total':total,'suffix_slot_correct_by_gauge':suffix_correct,
            'suffix_membership':suffix,'suffix_total':total_suffix,
            'full_frozen_support':all(p in key['active'] for row in actual for p in row),
            'compatibility_only':not exact,'meaning_claim':False}


def execute(task):
    c,mode=task;name=c['name']+'_'+mode;folder=HERE/'results'/name;folder.mkdir()
    data=inputs.payload(c,mode)
    with (folder/'input.json').open('x',encoding='utf-8') as f:json.dump(data,f,sort_keys=True,separators=(',',':'))
    start=time.monotonic()
    process=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8')
    with (folder/'live_process.json').open('x',encoding='utf-8') as f:json.dump({'pid':process.pid,'parent_pid':os.getpid(),'monotonic_start':start,'deadline':660},f)
    killed=False;kill_record=None
    try:stdout,stderr=process.communicate(timeout=660)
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
    evaluation=evaluate(fit,c,mode)
    report={'case':c['name'],'mode':mode,'fit':fit,'evaluation':evaluation,'elapsed':elapsed,
            'parent_deadline':660,'reaped':process.poll() is not None,'exitcode':process.returncode,
            'kill_requested':killed,'kill_record':kill_record,'actual_target_fit':False,'full_key_information_supplied':False,
            'partial_key_information_supplied':'center and bank membership' if mode=='HB' else 'center only',
            'hashes':{p:sha(folder/p) for p in ['input.json','events.jsonl','progress.log','stdout.txt','stderr.txt'] if (folder/p).exists()}}
    with (folder/'result.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print(name,fit['status'] if fit else 'UNKNOWN_OR_ERROR','exact',evaluation.get('exact_order_depth_mod_reflection'),
          'gate',evaluation['completion_gate'],'elapsed',elapsed,flush=True)
    return report


def main():
    out=HERE/'results';assert not (out/'index.json').exists()
    budget=json.loads((out/'budget.json').read_text());pre=json.loads((out/'preflight.json').read_text())
    assert budget['status']=='PASS' and len(pre['tiny_cases'])==64 and len(pre['full_fixed_truth'])==8
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert sum(map(len,json.loads(corpus.read_text())['full'].values()))==1036
    cases=inputs.cases()
    binding={'current':{p:sha(HERE/p) for p in ['PROTOCOL.md','model.py','inputs.py','preflight.py','budget_child.py','budget_check.py','worker.py','run.py','FAILURES.md']},
             'case_sources':{c['name']:c['source_hashes'] for c in cases},
             'prior_kernel_sha256':sha(ROOT/'experiments/interior_recency/model.py'),
             'preflight_sha256':sha(out/'preflight.json'),'budget_sha256':sha(out/'budget.json'),'corpus_sha256':sha(corpus)}
    with (out/'bindings.json').open('x',encoding='utf-8') as f:json.dump(binding,f,indent=2)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results=list(pool.map(execute,[(c,mode) for c in cases for mode in ['H','HB']]))
    index={'experiment':'N85','variants':8,'actual_target_fits':0,'solution_claim':False,
           'information_is_supplied':True,'HB_all4_completion_gate':all(r['evaluation']['completion_gate'] for r in results if r['mode']=='HB'),
           'H_all4_completion_gate':all(r['evaluation']['completion_gate'] for r in results if r['mode']=='H'),
           'bindings_sha256':sha(out/'bindings.json'),
           'result_hashes':{r['case']+'_'+r['mode']:sha(out/(r['case']+'_'+r['mode'])/'result.json') for r in results}}
    with (out/'index.json').open('x',encoding='utf-8') as f:json.dump(index,f,indent=2)
    print('N85terminal;HB conditional gate',index['HB_all4_completion_gate'],'H gate',index['H_all4_completion_gate'],'no blind-key or solution claim.',flush=True)


if __name__=='__main__':main()
