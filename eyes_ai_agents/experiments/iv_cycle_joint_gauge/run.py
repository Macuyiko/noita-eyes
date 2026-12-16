import hashlib,json,sys
from pathlib import Path
from process import supervise
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()

def image(lengths,t,p):
    start=0
    for n in lengths:
        if p<start+n:return start+(p-start+t)%n
        start+=n

def diagnostic(v,key):
    good=total=0;first=None
    for j,row in enumerate(v['rows']):
        own={x:x for x in range(83) if x!=v['u']};top=v['u']
        for k,c in enumerate(row):
            if k==0:
                if c!=top:own[top]=own.pop(c)
            else:
                x=own.pop(c);own[top]=x;t=k-1
                if k>=2*len(row)//3:
                    yes=image(v['cycle_lengths'],t,key['q'][v['labels'].index(x)]) in key['S'];good+=yes;total+=1
                    if not yes and first is None:first=[j,k]
            top=c
    return dict(suffix_admitted=good,suffix_total=total,first_failure_panel_fullpos=first)

def main():
    src=json.loads((P/'inputs.json').read_text());runtime=next(iter(src['runtime']))
    for p,h in src['bindings'].items():assert sha(ROOT/p)==h
    for p,h in src['runtime'].items():assert sha(p)==h
    def invoke(name,budget):
        j=src['jobs'][name];job=P/j['path'];assert sha(job)==j['sha256'];print('START',name,budget,flush=True)
        rec=supervise(P,name,[runtime,'-B',str(P/'worker.py'),str(job),str(P/(name+'.result.json'))],budget)
        key=None
        if rec['status']=='PROCESS_EXIT0':
            events=[json.loads(l) for l in (P/rec['stdout']).read_text().splitlines()];assert events[-1]['event']=='END' and events[-1]['result_sha256']==rec['result_sha256'];key=json.loads((P/(name+'.result.json')).read_text())
        print('END',name,rec['status'],key['status'] if key else None,round(rec['elapsed'],3),flush=True)
        return rec,key
    if sys.argv[1]=='--runtime':
        assert not (P/'runtime_report.json').exists();records=[]
        for name,budget in [('zero',0),('spin',1),('php',1),('batch',30)]:
            rec,_=invoke(name,budget);records.append(rec)
        (P/'runtime_report.json').write_text(json.dumps(dict(status='N213_RUNTIME_OBSERVED',records=records,inputs_sha256=sha(P/'inputs.json')),indent=2)+'\n')
    else:
        assert sys.argv[1]=='--fits' and not (P/'report.json').exists()
        pre=json.loads((P/'preflight_audit.json').read_text());assert pre['status']=='PASS_N213_PREFLIGHT' and pre['inputs_sha256']==sha(P/'inputs.json') and pre['runtime_report_sha256']==sha(P/'runtime_report.json')
        for p,h in pre['bindings'].items():assert sha(ROOT/p)==h
        records=[];globals=[]
        for v in [v for v in src['views'] if v['kind']!='global']:
            rec,key=invoke(v['name'],120);rec['worker_result_status']=key['status'] if key else None
            if key is not None and key['status']=='SAT':rec['frozen_diagnostic']=diagnostic(v,key)
            rec['gate_passed']=v['kind']!='control' and key is not None and key['status']=='SAT' and rec['frozen_diagnostic']['suffix_admitted']==348
            records.append(rec);(P/'partial_records.json').write_text(json.dumps(records,indent=2)+'\n')
            if v['kind']=='source':
                g=next(g for g in src['views'] if g['kind']=='global' and g['pair']==v['pair'])
                assert src['jobs'][g['name']]['sha256']==src['jobs'][v['name']]['sha256']
                entry=dict(name=g['name'],source=v['name'],status='UNRUN_NO_SOURCE_WITNESS')
                if key is not None and key['status']=='SAT':
                    entry.update(status='TRANSPORTED_KEY_CHECK',source_result_sha256=rec['result_sha256'],frozen_diagnostic=diagnostic(g,key))
                    assert entry['frozen_diagnostic']==rec['frozen_diagnostic']
                globals.append(entry)
        report=dict(status='COMPLETE_N213_JOINT_CYCLE_ORACLE',records=records,source_gate_passed=all(r['gate_passed'] for r in records if not r['name'].startswith('control')),
                    global_transports=globals,inputs_sha256=sha(P/'inputs.json'),preflight_audit_sha256=sha(P/'preflight_audit.json'),actual_fits=0)
        (P/'report.json').write_text(json.dumps(report,indent=2)+'\n');print('COMPLETE gate',report['source_gate_passed'],flush=True)
if __name__=='__main__':main()
