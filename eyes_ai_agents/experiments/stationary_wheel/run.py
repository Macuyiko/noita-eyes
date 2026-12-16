import subprocess,sys,time
import numpy as np
from common import *
def score(C,W,q):return sum(int(C[a,b])*float(W[(q[b]-q[a])%83]) for a,b in zip(*np.nonzero(C)))
def evaluate(fit,s,prep,folder):
    if not fit:return dict(gate=False,reason='NO_CANDIDATE')
    q=fit['q'];decoded,traces=decode(ring(),q,s['raw_rows']);cuts=prep['cuts'];good=[sum(a==b for r,t,c in zip(decoded,s['plain'],cuts) for a,b in zip(r[:c] if part==0 else r[c:],t[:c] if part==0 else t[c:])) for part in (0,1)];invalid=[sum(not v[3] for tr,c in zip(traces,cuts) for v in (tr[:c] if part==0 else tr[c:])) for part in (0,1)];kern=np.load(folder/'kernel.npz',allow_pickle=False);labels=read(folder/'spectral.json')['labels'];truecanon=[s['q'][raw] for raw in labels]
    # Oracle translations are diagnostics, never candidate selection.
    errors=[]
    for shift in range(83):errors.append(sum(min((a+shift-b)%83,(b-a-shift)%83) for a,b in zip(q,s['q']))/83)
    return dict(gate=invalid[0]==0 and good[0]>=.9*688 and good[1]>=.9*348,correct=good,totals=[688,348],invalid=invalid,exact_q=q==s['q'],q_matches=sum(a==b for a,b in zip(q,s['q'])),oracle_translation_min_mean_circular_error=min(errors),oracle_translation=int(np.argmin(errors)),true_q_composite_score=score(kern['counts'],kern['W'],truecanon),decoded=decoded,traces=traces)
def execute(name,prep):
    folder=OUT/name;assert not (folder/'result.json').exists();started=time.monotonic();p=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8');save(folder/'process.json',dict(pid=p.pid,parent_limit=120));killed=False;kill=None;print('START',name,p.pid,flush=True)
    try:stdout,stderr=p.communicate(timeout=120)
    except subprocess.TimeoutExpired:
        if p.poll() is None:
            killed=True;r=subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True,text=True);kill=dict(exitcode=r.returncode,stdout=r.stdout,stderr=r.stderr)
        stdout,stderr=p.communicate()
    (folder/'stdout.txt').write_text(stdout,encoding='utf-8');(folder/'stderr.txt').write_text(stderr,encoding='utf-8');fit=json.loads(stdout) if p.returncode==0 and not killed else None;ev=evaluate(fit,read(folder/'source.json'),prep,folder);result=dict(case=name,fit=fit,evaluation=ev,exitcode=p.returncode,reaped=p.poll() is not None,kill_requested=killed,kill_record=kill,parent_limit=120,elapsed_seconds=time.monotonic()-started,hashes={f.name:sha(f) for f in folder.iterdir() if f.is_file()});save(folder/'result.json',result);print('DONE',name,ev.get('correct'),ev.get('invalid'),ev.get('oracle_translation_min_mean_circular_error'),round(result['elapsed_seconds'],3),flush=True);return result
def main():
    prep=read(OUT/'preparation.json');assert not (OUT/'index.json').exists()
    for f,h in prep['code'].items():assert sha(HERE/f)==h
    results=[execute(f'plant{i}',prep) for i in range(2)];firstpass=all(r['evaluation']['gate'] for r in results)
    if firstpass:
        for i in range(2,4):results.append(execute(f'plant{i}',prep))
        if all(r['evaluation']['gate'] for r in results):
            for i in range(4):results.append(execute(f'conjugate{i}',prep))
    names=[r['case'] for r in results];jobs=[f'plant{i}' for i in range(4)]+[f'conjugate{i}' for i in range(4)];save(OUT/'index.json',dict(experiment='N129',first_stage_passed=firstpass,capability_gate=len(results)==8 and all(r['evaluation']['gate'] for r in results),performed=names,unrun=[n for n in jobs if n not in names],result_hashes={n:sha(OUT/n/'result.json') for n in names},actual_fits=0,solution_claim=False));print('TERMINAL',names,'gate',firstpass,flush=True)
if __name__=='__main__':main()
