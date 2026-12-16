import hashlib,json,sys
from pathlib import Path
from encoding import build
from process import supervise
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda v:hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def evaluate(wrapper,raw,source=None):
    if wrapper['process']['status']!='PROCESS_EXIT0' or wrapper['fit'] is None:return {'status':wrapper['process']['status'],'passed':False}
    fit=wrapper['fit']
    if fit['status']!='SAT':return {'status':fit['status'],'passed':False,'error':'UNSAT on supplied feasible source' if source else None}
    ctx=build([r[:2*len(r)//3] for r in raw]);values=set(fit['assignment']);assert all(any(l in values for l in c) for c in ctx['clauses']);q=[]
    for row in ctx['Q']:
        picks=[r for r,v in enumerate(row) if v in values];assert len(picks)==1;q.append(picks[0])
    S=[s for s,v in enumerate(ctx['U']) if v in values];assert sorted(q)==list(range(83)) and q[0]==0 and len(S)<=37;codes=[[(q[c]-q[r[0]]-t)%83 for t,c in enumerate(r[1:])] for r in raw];prefix=sum(p in S for r,ps in zip(raw,codes) for t,p in enumerate(ps) if t<2*len(r)//3-1);suffix=sum(p in S for r,ps in zip(raw,codes) for t,p in enumerate(ps) if t>=2*len(r)//3-1);assert prefix==679
    out={'status':'CHECKED_SAT_PREFIX_WITNESS','passed':True,'q':q,'S':S,'declared_support_size':len(S),'prefix_support_size':len({p for r,ps in zip(raw,codes) for p in ps[:2*len(r)//3-1]}),'prefix_membership':prefix,'suffix_membership':suffix,'frozen_key_sha256':digest([q,S]),'body_codes':codes,'body_sha256':digest(codes),'scope':'Compatibility only; no letter mapping or historical key recovered.'}
    if source is not None:out.update(source_q_matches=sum(a==b for a,b in zip(q,source['q'])) ,source_S_matches=S==source['S'],exact_suffix_codes=sum(p==truth[t] for r,ps,truth in zip(raw,codes,source['body_codes']) for t,p in enumerate(ps) if t>=2*len(r)//3-1))
    return out
def main():
    assert not (P/'report.json').exists();s=json.loads((P/'inputs.json').read_text());pre=json.loads((P/'preflight_audit.json').read_text());assert pre['status']=='PASS_LOCAL_COUNTER_INPUT_AUDIT' and pre['inputs_sha256']==sha(P/'inputs.json') and pre['code']['run.py']==sha(Path(__file__));records=[];unrun=[];gate=True
    for n,h in pre['code'].items():assert sha(P/n)==h
    def execute(name,rows):
        prefix=[r[:2*len(r)//3] for r in rows];job={'name':name,'prefix':prefix,'n':83,'cap':37,'seconds':90,'output':name+'_fit.json','bindings':{n:sha(P/n) for n in ('encoding.py','worker.py')}};path=P/(name+'_job.json');assert not path.exists();path.write_text(json.dumps(job,indent=2)+'\n');print(json.dumps({'event':'JOB_START','name':name}),flush=True);process=supervise(P,name,[sys.executable,'-X','utf8','-B',str(P/'worker.py'),str(path)],90);fitpath=P/job['output'];fit=json.loads(fitpath.read_text()) if fitpath.exists() else None;wrapper={'name':name,'process':process,'fit':fit,'fit_sha256':sha(fitpath) if fit else None,'job_sha256':sha(path)};(P/(name+'_process.json')).write_text(json.dumps(wrapper,indent=2)+'\n');print(json.dumps({'event':'JOB_TERMINAL','name':name,'process_status':process['status'],'returncode':process['returncode'],'worker_status':fit.get('status') if fit else None,'seconds':process['seconds_total']}),flush=True);return wrapper
    for j,source in enumerate(s['sources']):
        if not gate:unrun.extend([f'plant{j}_original',f'plant{j}_conjugate']);continue
        pair=[execute(f'plant{j}_'+kind,source['raw'] if kind=='original' else source['conjugate_raw']) for kind in ('original','conjugate')]
        for k,wrapper in enumerate(pair):
            rows=source['raw'] if k==0 else source['conjugate_raw'];truth={**source,'q':source['q'] if k==0 else source['conjugate_q']};ev=evaluate(wrapper,rows,truth);records.append({'name':wrapper['name'],'process_sha256':sha(P/(wrapper['name']+'_process.json')),'evaluation':ev});gate=gate and ev['passed'];print(json.dumps({'event':'EVALUATED','name':wrapper['name'],'status':ev['status'],'passed':ev['passed'],'suffix_membership':ev.get('suffix_membership')}),flush=True)
    actualfits=0
    if gate:
        actual=list(json.loads((ROOT/'data/corpus.json').read_text())['full'].values());assert digest(actual)==s['actual_sha256']
        for name,rows in [('target',actual),('global',s['global_raw'])]+[(c['name'],c['raw']) for c in s['controls']]:
            wrapper=execute(name,rows);records.append({'name':name,'process_sha256':sha(P/(name+'_process.json')),'evaluation':evaluate(wrapper,rows)});actualfits+=1
    else:unrun.extend(['target','global','matched0','matched1'])
    report={'gate_passed':gate,'records':records,'unrun':unrun,'actual_control_fits':actualfits,'inputs_sha256':sha(P/'inputs.json'),'preflight_audit_sha256':sha(P/'preflight_audit.json'),'run_sha256':sha(Path(__file__))};(P/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'terminal':True,'gate':gate,'actual_control_fits':actualfits,'unrun':unrun}),flush=True)
if __name__=='__main__':main()
