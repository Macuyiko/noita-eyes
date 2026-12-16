import hashlib,json
from pathlib import Path
from process import supervise
from validation import boolean_oracle,cnf_check
from query_reference import fixed_exists
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
FIELDS=('variables','clauses','atmost_constraints','formula_sha256','observations_sha256')

def main():
    assert not (P/'report.json').exists();s=json.loads((P/'inputs.json').read_text());assert not s['actual_fits_authorized']
    for p,h in s['bindings'].items():assert sha(ROOT/p)==h
    for p,h in s['runtime'].items():assert sha(Path(p))==h
    runtime=list(s['runtime'])[0]
    def invoke(name,seconds):
        j=s['jobs'][name];jobpath=P/j['path'];assert sha(jobpath)==j['sha256'];cmd=[runtime,'-B',str(P/'worker.py'),str(jobpath),str(P/(name+'.result.json'))];print('WORKER_START',name,seconds,flush=True);rec=supervise(P,name,cmd,seconds);rec['job_sha256']=j['sha256'];result=None
        if rec['status']=='PROCESS_EXIT0':
            events=[json.loads(x) for x in (P/rec['stdout']).read_text().splitlines()];assert events[0]['event']=='WORKER_ENTER' and events[-1]['event']=='END';path=P/(name+'.result.json');assert sha(path)==events[-1]['result_sha256']==rec['result_sha256'];result=json.loads(path.read_text())
        print('WORKER_END',name,rec['status'],rec.get('returncode'),rec['elapsed'],flush=True);return rec,result
    pre=[];gate=True
    for name,seconds in (('zero',0),('spin',1),('php',1),('batch',30)):
        rec,result=invoke(name,seconds)
        if name=='zero':ok=not rec['launched'] and rec['status']=='UNKNOWN_ZERO_BUDGET'
        elif name in ('spin','php'):
            events=[json.loads(x) for x in (P/rec['stdout']).read_text().splitlines()];ok=rec['status']=='UNKNOWN_TIMEOUT' and rec['killed'] and rec['reaped'] and (name!='php' or any(e['event']=='SOLVE_ENTER' and e.get('assumption')==871 for e in events))
        else:
            ok=result is not None and result['status']=='BATCH_COMPLETE';checks=[]
            if ok:
                batch=json.loads((P/s['jobs']['batch']['path']).read_text());assert len(result['tiny'])==128
                for C,a in zip(batch['booleans'],result['booleans']):assert a['sat']==boolean_oracle(C)
                assert len(result['cards'])==128 and all(a==(sum(f['bits'][abs(x)-1]==(x>0) for x in f['lits'])<=f['bound']) for f,a in zip(batch['cards'],result['cards']))
                for job,a in zip(batch['tiny'],result['tiny']):
                    exists=fixed_exists(job['rows'],4,job['cap'],job['head']);assert (a['status']=='SAT')==exists and a['assumed_head']==job['head']
                    if exists:
                        assert a['u']==job['head'];check=cnf_check(job,a);assert all(check[k]==a[k] for k in FIELDS);checks.append(check)
                    else:checks.append({'fixed_head_oracle_unsat':True})
                rec['independent_batch_checks']=checks
        rec['gate_passed']=ok;pre.append(rec);gate=gate and ok
    (P/'preflight.json').write_text(json.dumps({'gate_passed':gate,'records':pre},indent=2)+'\n');records=[]
    if gate:
        for view in s['views']:
            name=view['name'];rec,a=invoke(name,30);rec['worker_result_status']=a['status'] if a else None
            if a and a['status']=='SAT':
                job=json.loads((P/s['jobs'][name]['path']).read_text());assert a['u']==job['head'];check=cnf_check(job,a);assert all(check[k]==a[k] for k in FIELDS);rec['independent_key_check']=check
            records.append(rec)
    out={'status':'COMPLETE_N194_ORACLE_ONLY','runtime_gate_passed':gate,'records':records,'unrun':[] if gate else [v['name'] for v in s['views']],'actual_control_fits':0,'inputs_sha256':sha(P/'inputs.json'),'preflight_sha256':sha(P/'preflight.json'),'producer_sha256':sha(P/'run.py')};(P/'report.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='records'}),flush=True)
if __name__=='__main__':main()
