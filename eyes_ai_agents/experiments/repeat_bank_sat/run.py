import concurrent.futures
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import model
from prepare import sha,read,save,digest
HERE=Path(__file__).resolve().parent;OUT=HERE/'results'
def evaluate(result,source,data):
    if not result or not result['witness']:return dict(gate=False,reason='NO_BANK_WITNESS',first_events_forecast=False)
    bits=result['witness']['bank'];events=model.events(source['rows'],83,data['H'],data['label_order']);prefix=[e for e in events if e['pos']<len(source['rows'][e['row']])-10];suffix=[e for e in events if e['pos']>=len(source['rows'][e['row']])-10]
    inferred=lambda e:model.decode(bits,e)
    truth=lambda e:source['selectors'][e['row']][e['pos']]-source['k']
    correct=lambda part,sign:sum(sign*inferred(e)==truth(e) for e in part)
    sign=max([1,-1],key=lambda sign:correct(prefix,sign));a=correct(prefix,sign);b=correct(suffix,sign);support=set(inferred(e) for e in prefix);suffix_in=sum(inferred(e) in support for e in suffix)
    assert result['witness']['ranks']==[inferred(e) for e in prefix] and result['witness']['prefix_rank_support']==sorted(support) and len(support)<=26
    left=set(source['deck'][:source['k']]);bank_correct=sum((bits[i] if sign==1 else 1-bits[i])==int(v in left) for i,v in enumerate(data['label_order']))
    gate=a>=.95*len(prefix) and b>=.9*len(suffix) and suffix_in>=.9*len(suffix)
    return dict(gate=gate,prefix_correct=a,prefix_total=len(prefix),suffix_correct=b,suffix_total=len(suffix),suffix_support=suffix_in,reflection=sign,bank_agreement=bank_correct,bank_total=82,first_events_forecast=False,
        scope='Given-H repeated signed-distance channel only; suffix raw already supplied to evaluator after bank frozen, no raw ciphertext/first-slot/plaintext forecast.')
def execute(name):
    folder=OUT/name;started=time.monotonic();env=os.environ.copy()
    for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS']:env[key]='1'
    p=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8',env=env)
    save(folder/'live_process.json',dict(pid=p.pid,parent_pid=os.getpid(),start=started,parent_deadline=240));killed=False;kill=None
    try:stdout,stderr=p.communicate(timeout=240)
    except subprocess.TimeoutExpired:
        if p.poll() is None:
            killed=True;k=subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True,text=True);kill=dict(exitcode=k.returncode,stdout=k.stdout,stderr=k.stderr)
        stdout,stderr=p.communicate()
    (folder/'stdout.txt').write_text(stdout,encoding='utf-8');(folder/'stderr.txt').write_text(stderr,encoding='utf-8');result=json.loads(stdout) if p.returncode==0 and not killed else None
    evaluation=evaluate(result,read(folder/'source.json'),read(folder/'input.json'));record=dict(case=name,result=result,evaluation=evaluation,exitcode=p.returncode,reaped=p.poll() is not None,kill_requested=killed,kill_record=kill,elapsed_seconds=time.monotonic()-started,parent_deadline=240,hashes={f:sha(folder/f) for f in ['input.json','source.json','stdout.txt','stderr.txt','live_process.json','events.jsonl'] if (folder/f).exists()});save(folder/'result.json',record)
    print(name,'done',result['status'] if result else 'PROCESS_FAILURE','gate',evaluation['gate'],'seconds',round(record['elapsed_seconds'],3),flush=True);return record
def main():
    prep=read(OUT/'preparation.json');pre=read(OUT/'preflight.json');assert prep['status']=='PREPARED' and pre['status']=='PASS' and pre['preparation_sha256']==sha(OUT/'preparation.json')
    for source in [prep,pre]:
        for f,h in source['hashes'].items():assert sha(HERE/f)==h
    # Two actual malformed worker calls must fail before solve events.
    negative=OUT/'negatives';negative.mkdir();negatives=[];base=read(OUT/'plant0_original/input.json')
    for kind in ['truth','suffix']:
        folder=negative/kind;folder.mkdir();data=json.loads(json.dumps(base))
        if kind=='truth':data['known_bank']=[0]*82
        else:data['rows'][0].append(0)
        save(folder/'input.json',data);p=subprocess.run([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(folder/'input.json')],capture_output=True,text=True,encoding='utf-8',timeout=30)
        assert p.returncode!=0 and not p.stdout.strip() and not (folder/'events.jsonl').exists();(folder/'stderr.txt').write_text(p.stderr,encoding='utf-8');negatives.append(dict(kind=kind,exitcode=p.returncode,input_sha256=sha(folder/'input.json'),stderr_sha256=sha(folder/'stderr.txt')))
    save(OUT/'bindings.json',dict(preparation_sha256=sha(OUT/'preparation.json'),preflight_sha256=sha(OUT/'preflight.json'),code={f:sha(HERE/f) for f in ['PROTOCOL.md','prepare.py','preflight.py','model.py','worker.py','run.py']},inputs={name:sha(OUT/name/'input.json') for name in prep['jobs']},sources={name:sha(OUT/name/'source.json') for name in prep['jobs']},negatives=negatives))
    first=['plant0_original','plant0_conjugate']
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(execute,first))
    admitted=all(r['evaluation']['gate'] for r in results)
    if admitted:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results+=list(pool.map(execute,[name for name in prep['jobs'] if name not in first]))
    save(OUT/'index.json',dict(experiment='N104',bindings_sha256=sha(OUT/'bindings.json'),performed=[r['case'] for r in results],unrun=[n for n in prep['jobs'] if n not in [r['case'] for r in results]],first_stage_passed=admitted,all_sources_repeat_gate=len(results)==8 and all(r['evaluation']['gate'] for r in results),result_hashes={r['case']:sha(OUT/r['case']/'result.json') for r in results},actual_fits=0,solution_claim=False))
    print('N104 terminal',len(results),'fits; first-stage',admitted,'all-source',len(results)==8 and all(r['evaluation']['gate'] for r in results),flush=True)
if __name__=='__main__':main()
