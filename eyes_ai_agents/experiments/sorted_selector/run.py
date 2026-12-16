import concurrent.futures
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import generate

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
# Reuse only the small, previously audited physical evaluator. Its native
# execution/generation entry points are never called in this experiment.
oldrun=ROOT/'experiments/joint_token_order/run.py'
binding=json.loads((ROOT/'experiments/joint_token_order/results/bindings.json').read_text())
assert generate.sha(oldrun)==binding['code']['run.py']
spec=importlib.util.spec_from_file_location('n95_frozen_physical_evaluator',oldrun);E=importlib.util.module_from_spec(spec);spec.loader.exec_module(E)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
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
    result=dict(case=name,fit=fit,evaluation=E.evaluate(fit,data,source),elapsed=time.monotonic()-start,exitcode=process.returncode,reaped=process.poll() is not None,
        parent_deadline=240,kill_requested=killed,kill_record=kill,hashes={f:generate.sha(folder/f) for f in ['input.json','source.json','stdout.txt','stderr.txt','live_process.json','events.jsonl','progress.log'] if (folder/f).exists()})
    generate.save(folder/'result.json',result);print(name,fit['status'] if fit else 'ERROR','gate',result['evaluation']['gate'],'seconds',result['elapsed'],flush=True);return result
def pair_protos(results):
    return bool(len(results)%2==0 and all(results[i]['fit'] and results[i+1]['fit'] and results[i]['fit']['model_proto_text_sha256']==results[i+1]['fit']['model_proto_text_sha256'] for i in range(0,len(results),2)))
def main():
    pre=read(OUT/'preflight.json');assert pre['status']=='PASS' and len(pre['padding'])==1334 and len(pre['tiny'])==64 and len(pre['fixed_truth'])==4
    for f,h in pre['hashes'].items():assert generate.sha(HERE/f)==h
    names=[f'plant{i}_{kind}' for i in range(4) for kind in ['original','renamed']]
    watchdog=ROOT/'experiments/bank_completion/results/budget.json';assert read(watchdog)['status']=='PASS'
    generate.save(OUT/'bindings.json',dict(code={f:generate.sha(HERE/f) for f in ['PROTOCOL.md','prepare.py','model.py','worker.py','generate.py','preflight.py','run.py']},
        evaluator_sha256=generate.sha(oldrun),prior_affine_binding_sha256=generate.sha(ROOT/'experiments/affine_token_slots/results/bindings.json'),
        preflight_sha256=generate.sha(OUT/'preflight.json'),eligibility_sha256=generate.sha(OUT/'eligibility.json'),watchdog_sha256=generate.sha(watchdog),
        token_kernel_sha256=generate.sha(ROOT/'experiments/bank_tokens/tokens.py'),inputs={n:generate.sha(OUT/n/'input.json') for n in names},sources={n:generate.sha(OUT/n/'source.json') for n in names}))
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(execute,names[:2]))
    stage1=all(r['evaluation']['gate'] for r in results) and pair_protos(results)
    if stage1:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results+=list(pool.map(execute,names[2:]))
    complete=len(results)==8;gate=complete and all(r['evaluation']['gate'] for r in results) and pair_protos(results)
    generate.save(OUT/'index.json',dict(experiment='N95',first_pair_gate=stage1,all4_fixedH_capability_gate=gate,actual_admission=False,actual_fits=0,solution_claim=False,
        conjugate_models_identical=pair_protos(results),planned_fits=8,performed_fits=len(results),unrun=names[len(results):],bindings_sha256=generate.sha(OUT/'bindings.json'),
        result_hashes={r['case']:generate.sha(OUT/r['case']/'result.json') for r in results}))
    print('N95stage1',stage1,'performed',len(results),'unrun',8-len(results),'all4fixedHgate',gate,'actualfits0',flush=True)
if __name__=='__main__':main()
