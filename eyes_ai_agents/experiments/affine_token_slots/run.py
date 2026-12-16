import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';PRIOR=ROOT/'experiments/joint_token_order/results'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def evaluate(fit,data,source):
    if not fit or not fit['key']:return dict(comparability_gate=False,reason='NO_CANDIDATE')
    key=fit['key'];d=key['deck'];k=key['depth'];S=set(key['active']);assert sorted(d)==list(range(83)) and d[k]==data['H'] and len(S)<=26 and k not in S and min(S|{k})==0 and max(S|{k})==82
    slots=[]
    for row in source['rows']:
        deck=list(d);q=[]
        for c in row:p=deck.index(c);q.append(p);deck.pop(p);deck.insert(k,c)
        slots.append(q)
    prefix=[row[:len(part)] for row,part in zip(slots,data['rows'])];assert prefix==key['prefix_slots'] and all(p in S for row in prefix for p in row)
    truth=source['key'];correct=[[0,0],[0,0]];membership=0
    for row,want,part in zip(slots,source['slots'],data['rows']):
        cut=len(part);membership+=sum(p in S for p in row[cut:])
        for g in [0,1]:
            target=[82-p if g else p for p in want];correct[g][0]+=sum(a==b for a,b in zip(row[:cut],target[:cut]));correct[g][1]+=sum(a==b for a,b in zip(row[cut:],target[cut:]))
    left=set(d[:k]);want=set(truth['deck'][:truth['depth']]);banks=[left==want,left==set(range(83))-{data['H']}-want]
    return dict(comparability_gate=any(banks[g] and correct[g][0]>=.95*946 and correct[g][1]>=81 for g in [0,1]) and membership>=81,
        banks_match_by_gauge=banks,correct_slots_by_gauge=correct,frozen_suffix_membership=membership,actual_admission=False)
def execute(name):
    folder=OUT/name;folder.mkdir()
    for f in ['input.json','source.json']:
        with (folder/f).open('xb') as output:output.write((PRIOR/name/f).read_bytes())
    start=time.monotonic();p=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8')
    save(folder/'live_process.json',dict(pid=p.pid,parent_pid=os.getpid(),deadline=240,start=start));killed=False;kill=None
    try:stdout,stderr=p.communicate(timeout=240)
    except subprocess.TimeoutExpired:
        if p.poll() is None:
            killed=True;r=subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True,text=True);kill=dict(exitcode=r.returncode,stdout=r.stdout,stderr=r.stderr)
        stdout,stderr=p.communicate()
    (folder/'stdout.txt').write_text(stdout,encoding='utf-8');(folder/'stderr.txt').write_text(stderr,encoding='utf-8')
    fit=json.loads(stdout) if p.returncode==0 and not killed else None
    result=dict(case=name,fit=fit,evaluation=evaluate(fit,read(folder/'input.json'),read(folder/'source.json')),elapsed=time.monotonic()-start,exitcode=p.returncode,
        reaped=p.poll() is not None,parent_deadline=240,kill_requested=killed,kill_record=kill,hashes={f:sha(folder/f) for f in ['input.json','source.json','stdout.txt','stderr.txt','live_process.json','events.jsonl','progress.log'] if (folder/f).exists()})
    save(folder/'result.json',result);print(name,fit['status'] if fit else 'ERROR','comparability',result['evaluation']['comparability_gate'],'seconds',result['elapsed'],flush=True);return result
def main():
    pre=read(OUT/'preflight.json');assert pre['status']=='PASS' and pre['identity_traces']==7776
    for f,h in pre['hashes'].items():assert sha(HERE/f)==h
    prior=read(PRIOR/'index.json');assert len(prior['result_hashes'])==8 and not prior['admission_gate']
    assert all(read(PRIOR/name/'result.json')['reaped'] for name in prior['result_hashes'])
    names=['plant0_original','plant0_renamed']
    save(OUT/'bindings.json',dict(code={f:sha(HERE/f) for f in ['PROTOCOL.md','prepare.py','model.py','preflight.py','worker.py','run.py']},preflight_sha256=sha(OUT/'preflight.json'),
        prior_index_sha256=sha(PRIOR/'index.json'),prior_model_sha256=sha(ROOT/'experiments/joint_token_order/model.py'),token_kernel_sha256=sha(ROOT/'experiments/bank_tokens/tokens.py'),
        inputs={name:sha(PRIOR/name/'input.json') for name in names},sources={name:sha(PRIOR/name/'source.json') for name in names}))
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(execute,names))
    same=bool(results[0]['fit'] and results[1]['fit'] and results[0]['fit']['model_proto_text_sha256']==results[1]['fit']['model_proto_text_sha256'])
    save(OUT/'index.json',dict(experiment='N94',fixed_pair_comparability=all(r['evaluation']['comparability_gate'] for r in results),conjugate_models_identical=same,
        actual_fits=0,actual_admission=False,solution_claim=False,bindings_sha256=sha(OUT/'bindings.json'),result_hashes={r['case']:sha(OUT/r['case']/'result.json') for r in results}))
    print('N94terminal,noactualadmission/solution',flush=True)
if __name__=='__main__':main()
