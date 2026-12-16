import os,subprocess,sys,time
from common import *
def stage_execute(folder,script,limit):
    started=time.monotonic();p=subprocess.Popen([sys.executable,'-X','utf8','-B',str(script),str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8');save(folder/'process.json',dict(pid=p.pid,parent_pid=os.getpid(),started=started,parent_limit=limit));killed=False;kill=None;print('START',folder.parent.name,folder.name,p.pid,flush=True)
    try:stdout,stderr=p.communicate(timeout=limit)
    except subprocess.TimeoutExpired:
        if p.poll() is None:
            killed=True;r=subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True,text=True);kill=dict(exitcode=r.returncode,stdout=r.stdout,stderr=r.stderr)
        stdout,stderr=p.communicate()
    (folder/'stdout.txt').write_text(stdout,encoding='utf-8');(folder/'stderr.txt').write_text(stderr,encoding='utf-8');fit=json.loads(stdout) if p.returncode==0 and not killed else None
    result=dict(fit=fit,exitcode=p.returncode,reaped=p.poll() is not None,kill_requested=killed,kill_record=kill,parent_limit=limit,elapsed_seconds=time.monotonic()-started,hashes={f.name:sha(f) for f in folder.iterdir() if f.is_file()});save(folder/'result.json',result);print('DONE',folder.parent.name,folder.name,fit['status'] if fit else 'PROCESS_FAILURE',round(result['elapsed_seconds'],3),flush=True);return result
def evaluate(exact,source,prep):
    if not exact or not exact['fit'] or not exact['fit']['q']:return dict(gate=False,reason='NO_COMPLETED_EXACT_KEY')
    fit=exact['fit'];q=fit['q'];decoded,traces=decode(source_ring(),q,source['raw_rows']);cuts=prep['cuts'];good=[sum(a==b for row,t,c in zip(decoded,source['plain'],cuts) for a,b in zip(row[:c] if part==0 else row[c:],t[:c] if part==0 else t[c:])) for part in (0,1)];invalid=[sum(not v[3] for tr,c in zip(traces,cuts) for v in (tr[:c] if part==0 else tr[c:])) for part in (0,1)]
    return dict(gate=invalid[0]==0 and good[0]>=.9*688 and good[1]>=.9*348,correct=good,totals=[688,348],invalid=invalid,exact_q=q==source['q'],q_matches=sum(a==b for a,b in zip(q,source['q'])),decoded=decoded,traces=traces)
def execute(name,prep,estimator):
    folder=OUT/name;assert not (folder/'result.json').exists();data=read(folder/'input.json');ef=folder/'estimator';ef.mkdir();save(ef/'input.json',data);estimated=stage_execute(ef,estimator/'worker.py',120);exact=None
    if estimated['fit']:
        xf=folder/'exact';xf.mkdir();save(xf/'input.json',dict(rows=data['rows'],ring=data['ring'],n=83,seed=130,wall=300,estimator_stdout_sha256=sha(ef/'stdout.txt')));exact=stage_execute(xf,HERE/'worker.py',360)
    ev=evaluate(exact,read(folder/'source.json'),prep);result=dict(case=name,estimator_result_sha256=sha(ef/'result.json'),exact_result_sha256=sha(folder/'exact/result.json') if exact else None,evaluation=ev);save(folder/'result.json',result);print('CASE',name,ev.get('correct'),ev['gate'],flush=True);return result
def main():
    assert not (OUT/'index.json').exists();prep=read(OUT/'preparation.json');derivation=read(HERE/'derivation.json');estimator=Path(derivation['estimator_directory'])
    for f,h in prep['code'].items():assert sha(HERE/f)==h
    for f,h in derivation['estimator'].items():assert sha(estimator/f)==h
    save(OUT/'bindings.json',dict(preparation_sha256=sha(OUT/'preparation.json'),run_sha256=sha(__file__)));results=[execute(f'plant{i}',prep,estimator) for i in range(2)];firstpass=all(r['evaluation']['gate'] for r in results)
    if firstpass:
        for i in range(2,4):results.append(execute(f'plant{i}',prep,estimator))
        if all(r['evaluation']['gate'] for r in results):
            for i in range(4):results.append(execute(f'conjugate{i}',prep,estimator))
    names=[r['case'] for r in results];jobs=[f'plant{i}' for i in range(4)]+[f'conjugate{i}' for i in range(4)];save(OUT/'index.json',dict(experiment='N130',first_stage_passed=firstpass,capability_gate=len(results)==8 and all(r['evaluation']['gate'] for r in results),performed=names,unrun=[n for n in jobs if n not in names],result_hashes={n:sha(OUT/n/'result.json') for n in names},actual_fits=0,solution_claim=False));print('TERMINAL',names,'gate',firstpass,flush=True)
if __name__=='__main__':main()
