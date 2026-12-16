import hashlib,json
from pathlib import Path
from process import supervise
from validation import boolean_oracle,oracle,replay
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    assert not (P/'report.json').exists();src=json.loads((P/'inputs.json').read_text());runtime=next(iter(src['runtime']))
    for p,h in src['runtime'].items():assert sha(Path(p))==h
    for p,h in src['bindings'].items():assert sha(ROOT/p)==h
    def invoke(name,seconds):
        meta=src['jobs'][name];jobpath=P/meta['path'];assert sha(jobpath)==meta['sha256'];print('WORKER_START',name,seconds,flush=True);rec=supervise(P,name,[runtime,'-B',str(P/'worker.py'),str(jobpath),str(P/(name+'.result.json'))],seconds);result=None
        if rec['status']=='PROCESS_EXIT0':
            events=[json.loads(line) for line in (P/rec['stdout']).read_text().splitlines()];assert events[0]['event']=='WORKER_ENTER' and events[-1]['event']=='END';path=P/(name+'.result.json');assert events[-1]['result_sha256']==rec['result_sha256']==sha(path);result=json.loads(path.read_text())
        print('WORKER_END',name,rec['status'],result['status'] if result else None,round(rec['elapsed'],3),flush=True);return rec,result
    pre=[];gate=True
    for name,budget in [('zero',0),('spin',1),('php',1),('batch',30)]:
        rec,result=invoke(name,budget)
        if name=='zero':ok=rec['status']=='UNKNOWN_ZERO_BUDGET' and not rec['launched']
        elif name in ('spin','php'):
            events=[json.loads(line) for line in (P/rec['stdout']).read_text().splitlines()];ok=rec['status']=='UNKNOWN_TIMEOUT' and rec['killed'] and rec['reaped'] and any(e['event']=='WORKER_ENTER' for e in events) and (name!='php' or any(e['event']=='SOLVE_ENTER' for e in events))
        else:
            ok=result is not None and result['status']=='BATCH_COMPLETE'
            if ok:
                job=json.loads((P/src['jobs']['batch']['path']).read_text());assert result['booleans']==[boolean_oracle(C) for C in job['booleans']];assert result['cards']==[sum(f['bits'][abs(v)-1]==(v>0) for v in f['lits'])<=f['bound'] for f in job['cards']]
                for j,key in zip(job['tiny'],result['tiny']):
                    truth=oracle(j['rows'],j['n'],j['cap']);assert key['status'] in ('SAT','UNSAT_UNVERIFIED') and (key['status']=='SAT')==truth
                    if truth:replay(j['rows'],j['n'],j['cap'],key)
        rec['gate_passed']=ok;pre.append(rec);gate=gate and ok
    runtime_gate=gate;records=[]
    if runtime_gate:
        for v in src['views']:
            rec,key=invoke(v['name'],120);ok=key is not None and key['status']=='SAT'
            if ok:job=json.loads((P/src['jobs'][v['name']]['path']).read_text());rec['prefix_replayed']=replay(job['rows'],83,30,key)
            rec['decision_gate_passed']=ok;rec['worker_result_status']=key['status'] if key else None;records.append(rec);gate=gate and ok
    out=dict(status='COMPLETE_N203',runtime_gate_passed=runtime_gate,source_gate_passed=gate and len(records)==4,preflight=pre,records=records,unrun_sources=[] if runtime_gate else [v['name'] for v in src['views']],actual_jobs='UNRUN_REQUIRES_SEPARATE_PROTOCOL',inputs_sha256=sha(P/'inputs.json'),producer_sha256=sha(P/'run.py'));(P/'report.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ('preflight','records')}),flush=True)
if __name__=='__main__':main()
