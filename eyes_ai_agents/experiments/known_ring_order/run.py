import os,subprocess,sys,time
from common import *
def evaluate(fit,source,prep):
    if not fit or not fit['q']:return dict(gate=False,reason='NO_COMPLETED_KEY')
    decoded,traces=decode(source_ring(),fit['q'],source['raw_rows']);cuts=prep['cuts'];truth=source['plain'];good=[sum(a==b for row,t,c in zip(decoded,truth,cuts) for a,b in zip(row[:c] if part==0 else row[c:],t[:c] if part==0 else t[c:])) for part in (0,1)];invalid=[sum(not t[3] for trace,c in zip(traces,cuts) for t in (trace[:c] if part==0 else trace[c:])) for part in (0,1)]
    return dict(gate=invalid[0]==0 and good[0]>=.9*688 and good[1]>=.9*348,correct=good,totals=[688,348],invalid=invalid,exact_q=fit['q']==source['q'],q_matches=sum(a==b for a,b in zip(fit['q'],source['q'])),decoded=decoded,traces=traces)
def execute(name,prep):
    folder=OUT/name;assert not (folder/'result.json').exists();start=time.monotonic();proc=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8');save(folder/'process.json',dict(pid=proc.pid,parent_pid=os.getpid(),start=start,parent_limit=360));print('START',name,proc.pid,flush=True);killed=False;kill=None
    try:stdout,stderr=proc.communicate(timeout=360)
    except subprocess.TimeoutExpired:
        if proc.poll() is None:
            killed=True;r=subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True,text=True);kill=dict(exitcode=r.returncode,stdout=r.stdout,stderr=r.stderr)
        stdout,stderr=proc.communicate()
    (folder/'stdout.txt').write_text(stdout,encoding='utf-8');(folder/'stderr.txt').write_text(stderr,encoding='utf-8');fit=json.loads(stdout) if proc.returncode==0 and not killed else None;ev=evaluate(fit,read(folder/'source.json'),prep)
    result=dict(case=name,fit=fit,evaluation=ev,exitcode=proc.returncode,reaped=proc.poll() is not None,kill_requested=killed,kill_record=kill,parent_limit=360,elapsed_seconds=time.monotonic()-start,hashes={p.name:sha(p) for p in folder.iterdir() if p.is_file()});save(folder/'result.json',result);print('DONE',name,fit['status'] if fit else 'PROCESS_FAILURE',ev.get('correct'),round(result['elapsed_seconds'],3),flush=True);return result
def main():
    assert not (OUT/'index.json').exists();prep=read(OUT/'preparation.json')
    for f,h in prep['code'].items():assert sha(HERE/f)==h
    save(OUT/'bindings.json',dict(preparation_sha256=sha(OUT/'preparation.json'),run_sha256=sha(__file__)))
    results=[execute(f'plant{i}',prep) for i in range(2)];firstpass=all(r['evaluation']['gate'] for r in results)
    if firstpass:
        for i in range(2,4):results.append(execute(f'plant{i}',prep))
        if all(r['evaluation']['gate'] for r in results):
            for i in range(4):results.append(execute(f'conjugate{i}',prep))
    names=[r['case'] for r in results];alljobs=[f'plant{i}' for i in range(4)]+[f'conjugate{i}' for i in range(4)]
    save(OUT/'index.json',dict(experiment='N128',first_stage_passed=firstpass,capability_gate=len(results)==8 and all(r['evaluation']['gate'] for r in results),performed=names,unrun=[n for n in alljobs if n not in names],result_hashes={n:sha(OUT/n/'result.json') for n in names},actual_fits=0,solution_claim=False));print('TERMINAL',names,'firstpass',firstpass,flush=True)
if __name__=='__main__':main()
