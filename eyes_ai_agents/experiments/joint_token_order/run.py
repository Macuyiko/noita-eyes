import concurrent.futures
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import generate

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def evaluate(fit,data,source):
    if not fit or not fit['key']:return dict(gate=False,reason='NO_CANDIDATE')
    key=fit['key'];d=key['deck'];k=key['depth'];S=set(key['active']);H=data['H'];truth=source['key']
    assert sorted(d)==list(range(83)) and d[k]==H and len(S)<=26 and k not in S
    assert min(S|{k})==0 and max(S|{k})==82
    q=[]
    for row in source['rows']:
        deck=list(d);ops=[]
        for c in row:p=deck.index(c);ops.append(p);deck.pop(p);deck.insert(k,c)
        q.append(ops)
    prefix=[row[:len(part)] for row,part in zip(q,data['rows'])]
    assert prefix==key['prefix_slots'] and all(p in S for row in prefix for p in row)
    total=sum(map(len,prefix));suffix=sum(len(row)-len(part) for row,part in zip(q,prefix));coverage=len({c for row in data['rows'] for c in row})
    correct=[[0,0],[0,0]];membership=0
    for row,want,part in zip(q,source['slots'],prefix):
        cut=len(part);membership+=sum(v in S for v in row[cut:])
        for gauge in [0,1]:
            target=[82-v if gauge else v for v in want];correct[gauge][0]+=sum(a==b for a,b in zip(row[:cut],target[:cut]));correct[gauge][1]+=sum(a==b for a,b in zip(row[cut:],target[cut:]))
    left=set(d[:k]);trueleft=set(truth['deck'][:truth['depth']]);banks=[left==trueleft,left==set(range(83))-{H}-trueleft]
    gate=coverage==83 and any(banks[g] and correct[g][0]>=.95*total and correct[g][1]>=.9*suffix for g in [0,1]) and membership>=.9*suffix
    exact=(d==truth['deck'] and k==truth['depth']) or (d==truth['deck'][::-1] and k==82-truth['depth'])
    return dict(gate=gate,prefix_replay=True,coverage=coverage,banks_match_by_gauge=banks,correct_slots_by_gauge=correct,prefix_total=total,suffix_total=suffix,
        frozen_suffix_membership=membership,exact_order_mod_reflection=exact,whole_historical_key_claim=False,meaning_claim=False)

def execute(name):
    folder=OUT/name;data=read(folder/'input.json');source=read(folder/'source.json');start=time.monotonic()
    process=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8')
    generate.save(folder/'live_process.json',dict(pid=process.pid,parent_pid=os.getpid(),deadline=240,start=start));killed=False;kill=None
    try:stdout,stderr=process.communicate(timeout=240)
    except subprocess.TimeoutExpired:
        if process.poll() is None:
            killed=True;r=subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],capture_output=True,text=True);kill=dict(exitcode=r.returncode,stdout=r.stdout,stderr=r.stderr)
        stdout,stderr=process.communicate()
    (folder/'stdout.txt').write_text(stdout,encoding='utf-8');(folder/'stderr.txt').write_text(stderr,encoding='utf-8')
    fit=json.loads(stdout) if process.returncode==0 and not killed else None
    report=dict(case=name,fit=fit,evaluation=evaluate(fit,data,source),elapsed=time.monotonic()-start,exitcode=process.returncode,reaped=process.poll() is not None,
        parent_deadline=240,kill_requested=killed,kill_record=kill,hashes={f:generate.sha(folder/f) for f in ['input.json','source.json','stdout.txt','stderr.txt','live_process.json','events.jsonl','progress.log'] if (folder/f).exists()})
    generate.save(folder/'result.json',report);print(name,fit['status'] if fit else 'ERROR','gate',report['evaluation']['gate'],'seconds',report['elapsed'],flush=True);return report

def main():
    assert not (OUT/'index.json').exists();pre=read(OUT/'preflight.json');assert pre['status']=='PASS' and len(pre['tiny'])==64 and len(pre['fixed_truth'])==4
    for f,h in pre['hashes'].items():assert generate.sha(HERE/f)==h
    watchdog=ROOT/'experiments/bank_completion/results/budget.json';assert read(watchdog)['status']=='PASS'
    corpus=ROOT/'data/corpus.json';assert generate.sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    names=[f'plant{i}_{mode}' for i in range(4) for mode in ['original','renamed']]
    generate.save(OUT/'bindings.json',dict(code={f:generate.sha(HERE/f) for f in ['PROTOCOL.md','model.py','generate.py','preflight.py','worker.py','run.py']},
        sources={name:generate.sha(OUT/name/'source.json') for name in names},inputs={name:generate.sha(OUT/name/'input.json') for name in names},
        preflight_sha256=generate.sha(OUT/'preflight.json'),watchdog_sha256=generate.sha(watchdog),token_kernel_sha256=generate.sha(ROOT/'experiments/bank_tokens/tokens.py'),corpus_sha256=generate.sha(corpus)))
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(execute,names))
    sameprotos=all(results[2*i]['fit'] and results[2*i+1]['fit'] and results[2*i]['fit']['model_proto_text_sha256']==results[2*i+1]['fit']['model_proto_text_sha256'] for i in range(4))
    gate=all(r['evaluation']['gate'] for r in results) and sameprotos
    generate.save(OUT/'index.json',dict(experiment='N93',all4_original_gate=all(r['evaluation']['gate'] for r in results[::2]),admission_gate=gate,conjugate_models_identical=sameprotos,
        actual_fits=0,solution_claim=False,bindings_sha256=generate.sha(OUT/'bindings.json'),result_hashes={r['case']:generate.sha(OUT/r['case']/'result.json') for r in results}))
    print('N93fixedHjointmechanicalgate',gate,'actualfits0',flush=True)
if __name__=='__main__':main()
