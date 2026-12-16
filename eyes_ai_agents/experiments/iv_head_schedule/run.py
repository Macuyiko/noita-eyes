import hashlib,json,sys
from pathlib import Path
from process import supervise
from validation import boolean_oracle,oracle,cnf_check
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    assert not (P/'report.json').exists();src=json.loads((P/'inputs.json').read_text());runtime=list(src['runtime'])[0]
    for p,h in src['runtime'].items():assert sha(Path(p))==h
    for p,h in src['bindings'].items():assert sha(ROOT/p)==h
    pre=[];records=[];gate=True
    def invoke(name,seconds):
        j=src['jobs'][name];jobpath=P/j['path'];assert sha(jobpath)==j['sha256'];command=[runtime,'-B',str(P/'worker.py'),str(jobpath),str(P/(name+'.result.json'))];print('WORKER_START',name,seconds,flush=True);receipt=supervise(P,name,command,seconds);receipt['job_sha256']=j['sha256'];result=None
        if receipt['status']=='PROCESS_EXIT0':
            events=[json.loads(line) for line in (P/receipt['stdout']).read_text().splitlines()];assert events[0]['event']=='WORKER_ENTER' and events[-1]['event']=='END';path=P/(name+'.result.json');assert events[-1]['result_sha256']==sha(path)==receipt['result_sha256'];result=json.loads(path.read_text())
        print('WORKER_END',name,receipt['status'],receipt.get('returncode'),receipt['elapsed'],flush=True);return receipt,result
    for name,seconds in (('zero',0),('spin',1),('php',1),('limited',7),('batch',30)):
        rec,result=invoke(name,seconds);pre.append(rec)
        if name=='zero':ok=rec['status']=='UNKNOWN_ZERO_BUDGET' and not rec['launched']
        elif name in ('spin','php'):
            events=[json.loads(line) for line in (P/rec['stdout']).read_text().splitlines()];ok=rec['status']=='UNKNOWN_TIMEOUT' and rec['reaped'] and rec['killed'] and any(e['event']=='WORKER_ENTER' for e in events) and (name!='php' or any(e['event']=='SOLVE_ENTER' for e in events))
        elif name=='limited':
            ok=result is not None and result['status']=='LIMITED_COMPLETE' and len(result['probes'])==3 and result['probes'][0]=={'requested_quantum':0,'native_called':False,'result':None} and all(p['native_called'] and p['requested_quantum']==q and p['result'] is None and all(p['after'][k]>=p['before'][k] for k in p['before']) for p,q in zip(result['probes'][1:],(1,7)))
        else:
            ok=result is not None and result['status']=='BATCH_COMPLETE';checks=[]
            if ok:
                batch=json.loads((P/src['jobs']['batch']['path']).read_text());assert len(result['booleans'])==64 and len(result['tiny'])==32
                for C,r in zip(batch['booleans'],result['booleans']):
                    assert r['sat']==boolean_oracle(C)
                    if r['sat']:assert all(any(r['assignment'][abs(x)-1]==(x>0) for x in row) for row in C)
                assert len(result['cards'])==128 and all(answer==(sum(f['bits'][abs(x)-1]==(x>0) for x in f['lits'])<=f['bound']) for f,answer in zip(batch['cards'],result['cards']))
                for job,r in zip(batch['tiny'],result['tiny']):
                    exists=oracle(job['rows'],job['n'],job['cap']);assert (r['status']=='SAT')==exists
                    if exists:
                        check=cnf_check(job,r);assert all(check[k]==r[k] for k in ('variables','clauses','atmost_constraints','formula_sha256','observations_sha256'));checks.append(check)
                    else:checks.append({'tiny_oracle_unsat':True})
                rec['independent_batch_checks']=checks
        rec['gate_passed']=ok;gate=gate and ok
    (P/'preflight.json').write_text(json.dumps({'gate_passed':gate,'records':pre},indent=2)+'\n');runtime_gate=gate
    if gate:
        for view in src['source_views']:
            name=view['name'];rec,result=invoke(name,120);rec['worker_result_status']=result['status'] if result else None;ok=result is not None and result['status']=='SAT'
            if ok:
                job=json.loads((P/src['jobs'][name]['path']).read_text());check=cnf_check(job,result);assert all(check[k]==result[k] for k in ('variables','clauses','atmost_constraints','formula_sha256','observations_sha256'));rec['independent_key_check']=check
            rec['decision_gate_passed']=ok;records.append(rec);gate=gate and ok
    source_gate=gate and runtime_gate and len(records)==4
    if source_gate:
        for ds in src['datasets']:
            name=ds['name'];rec,result=invoke(name,120);rec['worker_result_status']=result['status'] if result else None
            if result is not None and result['status']=='SAT':
                job=json.loads((P/src['jobs'][name]['path']).read_text());check=cnf_check(job,result);assert all(check[k]==result[k] for k in ('variables','clauses','atmost_constraints','formula_sha256','observations_sha256'));rec['independent_key_check']=check
            records.append(rec)
    diagnostics=[]
    if runtime_gate and not source_gate:
        for i in range(2):
            name='head_oracle'+str(i);rec,result=invoke(name,30);rec['worker_result_status']=result['status'] if result else None
            if result is not None and result['status']=='SAT':
                job=json.loads((P/src['jobs'][name]['path']).read_text());assert result['u']==job['head'];check=cnf_check(job,result);assert all(check[k]==result[k] for k in ('variables','clauses','atmost_constraints','formula_sha256','observations_sha256'));rec['independent_key_check']=check
            diagnostics.append(rec)
    unrun=[v['name'] for v in src['source_views']] if not runtime_gate else []
    if not source_gate:unrun += [v['name'] for v in src['datasets']]
    out={'status':'COMPLETE_N193','runtime_gate_passed':runtime_gate,'source_gate_passed':source_gate,'records':records,'oracle_diagnostics':diagnostics,'unrun':unrun,'inputs_sha256':sha(P/'inputs.json'),'preflight_sha256':sha(P/'preflight.json'),'producer_sha256':sha(P/'run.py')};(P/'report.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ('records','oracle_diagnostics')}),flush=True)
if __name__=='__main__':main()
