"""First compatible completion, frozen before original-key/suffix diagnostics."""
import concurrent.futures
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
spec=importlib.util.spec_from_file_location('n86_n85_inputs',ROOT/'experiments/bank_completion/inputs.py')
I=importlib.util.module_from_spec(spec);spec.loader.exec_module(I)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)

def evaluate(fit,c):
    if not fit or not fit.get('key'):return {'primitive_gate':False,'reason':'NO_WITNESS'}
    key=fit['key'];d=key['deck'];k=key['depth'];S=set(key['active']);slots=[]
    assert sorted(d)==list(range(83)) and d[k]==c['H'] and set(d[:k])==set(c['left'])
    assert len(S)<=26 and k not in S
    for row in c['rows']:
        a=list(d);q=[]
        for ch in row:p=a.index(ch);q.append(p);a.pop(p);a.insert(k,ch)
        slots.append(q)
    prefixes=[q[:len(row)] for q,row in zip(slots,c['prefixes'])]
    assert prefixes==key['prefix_slots'] and {p for q in prefixes for p in q}==S
    assert all(slots[a][s:s+l]==slots[b][t:t+l] for a,s,b,t,l in c['alignments'])
    truth=c['truth']['key'];exact=(d==truth['deck'] and k==truth['depth']) or (d==truth['deck'][::-1] and k==82-truth['depth'])
    correct=[0,0];suffix_correct=[0,0];suffix=0;total=0
    for q,old,row in zip(slots,c['truth']['slots'],c['prefixes']):
        cut=len(row);suffix+=sum(p in S for p in q[cut:]);total+=len(q)-cut
        for gauge in [0,1]:
            want=[82-p if gauge else p for p in old]
            correct[gauge]+=sum(a==b for a,b in zip(q[:cut],want[:cut]))
            suffix_correct[gauge]+=sum(a==b for a,b in zip(q[cut:],want[cut:]))
    return dict(primitive_gate=True,exact_order_mod_reflection=exact,prefix_total=sum(map(len,c['prefixes'])),
                prefix_correct_by_gauge=correct,suffix_correct_by_gauge=suffix_correct,suffix_membership=suffix,
                suffix_total=total,original_key_recovery_claim=False,meaning_claim=False)

def execute(c):
    folder=HERE/'results'/c['name'];folder.mkdir()
    payload=dict(rows=c['prefixes'],n=83,H=c['H'],left=c['left'],cap=26,alignments=c['alignments'],allow_center=False,budget=2000000,wall=120)
    save(folder/'input.json',payload);start=time.monotonic()
    process=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8')
    save(folder/'live_process.json',dict(pid=process.pid,parent_pid=os.getpid(),deadline=180,start=start))
    killed=False;kill=None
    try:stdout,stderr=process.communicate(timeout=180)
    except subprocess.TimeoutExpired:
        if process.poll() is None:
            killed=True;r=subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],capture_output=True,text=True)
            kill=dict(exitcode=r.returncode,stdout=r.stdout,stderr=r.stderr)
        stdout,stderr=process.communicate()
    elapsed=time.monotonic()-start
    (folder/'stdout.txt').write_text(stdout,encoding='utf-8');(folder/'stderr.txt').write_text(stderr,encoding='utf-8')
    fit=json.loads(stdout) if process.returncode==0 and not killed else None
    # Raw output is permanently saved before evaluating truth or suffixes.
    report=dict(case=c['name'],fit=fit,evaluation=evaluate(fit,c),elapsed=elapsed,exitcode=process.returncode,
                reaped=process.poll() is not None,kill_requested=killed,kill_record=kill,parent_deadline=180,
                hashes={f:sha(folder/f) for f in ['input.json','stdout.txt','stderr.txt','live_process.json']})
    save(folder/'result.json',report)
    print(c['name'],fit['status'] if fit else 'ERROR','tests',fit.get('tests') if fit else None,'seconds',elapsed,flush=True)
    return report

def main():
    out=HERE/'results';assert not (out/'index.json').exists()
    pre=json.loads((out/'preflight.json').read_text());assert pre['status']=='PASS' and len(pre['tiny_cases'])==64
    assert all(sha(HERE/f)==h for f,h in pre['hashes'].items())
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert sum(map(len,json.loads(corpus.read_text())['full'].values()))==1036
    cases=I.cases()
    save(out/'bindings.json',dict(code={f:sha(HERE/f) for f in ['PROTOCOL.md','engine.py','preflight.py','worker.py','run.py']},
        input_binder_sha256=sha(ROOT/'experiments/bank_completion/inputs.py'),token_kernel_sha256=sha(ROOT/'experiments/bank_tokens/tokens.py'),
        preflight_sha256=sha(out/'preflight.json'),case_sources={c['name']:c['source_hashes'] for c in cases},corpus_sha256=sha(corpus)))
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(execute,cases))
    save(out/'index.json',dict(experiment='N86',all4_primitive_gate=all(r['evaluation']['primitive_gate'] for r in results),
        actual_fits=0,original_key_recovery_claim=False,solution_claim=False,bindings_sha256=sha(out/'bindings.json'),
        result_hashes={r['case']:sha(out/r['case']/'result.json') for r in results}))

if __name__=='__main__':main()
