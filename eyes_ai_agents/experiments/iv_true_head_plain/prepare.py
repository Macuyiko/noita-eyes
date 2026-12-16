import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    assert not (P/'inputs.json').exists();prior=ROOT/'experiments/iv_native_cardinality';s=json.loads((prior/'inputs.json').read_text());a=json.loads((prior/'audit.json').read_text());assert a['status']=='PASS_N192_NATIVE_CARDINALITY_AUDIT' and a['report_sha256']==sha(prior/'report.json') and not a['source_gate_passed'];oldfail=ROOT/'experiments/iv_head_schedule';b=json.loads((oldfail/'audit.json').read_text());assert b['status']=='PASS_N193_LIMITED_RUNTIME_FAILURE_AUDIT' and b['report_sha256']==sha(oldfail/'report.json')
    for name in ('encoding.py','independent_native.py','independent_schema.py','process.py','validation.py'):assert (P/name).read_bytes()==(prior/name).read_bytes()
    worker=(P/'worker.py').read_text();assert 'solve_limited' not in worker and 'conf_budget' not in worker
    batch=json.loads((prior/s['jobs']['batch']['path']).read_text());tiny=[]
    for original in batch['tiny']:
        for head in range(4):tiny.append({**original,'mode':'oracle','name':original['name']+'_h'+str(head),'head':head})
    jobs={'zero':{'mode':'spin'},'spin':{'mode':'spin'},'php':{'mode':'php'},'batch':{**batch,'tiny':tiny}};views=[];truekeys={}
    for i,v in enumerate(s['source_views']):
        p=s['sources'][i//2];u=p['u'];G=p['G'];A=p['A']
        if i%2:
            pi=v['pi'];u=pi[u];GG=[0]*83
            for x in range(83):GG[pi[x]]=pi[G[x]]
            G=GG;A=sorted(pi[x] for x in A)
        name='oracle_'+v['name'];oldjob=json.loads((prior/s['jobs'][v['name']]['path']).read_text());jobs[name]={**oldjob,'mode':'oracle','name':name,'head':u};views.append({'name':name,'source_name':v['name'],'rows':v['rows']});truekeys[name]={'u':u,'G':G,'A':A}
    (P/'jobs').mkdir(exist_ok=True);files={}
    for name,job in jobs.items():
        p=P/'jobs'/(name+'.json');assert not p.exists();p.write_text(json.dumps(job,indent=2)+'\n');files[name]={'path':str(p.relative_to(P)).replace('\\','/'),'sha256':sha(p)}
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';bindings={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in (corpus,prior/'inputs.json',prior/'report.json',prior/'audit.json',oldfail/'report.json',oldfail/'audit.json',P/'PROTOCOL.md',P/'prepare.py',P/'run.py',P/'worker.py',P/'encoding.py',P/'independent_native.py',P/'independent_schema.py',P/'process.py',P/'validation.py',P/'query_reference.py')}
    out={'reused_prior':'N192','views':views,'truekeys':truekeys,'jobs':files,'runtime':s['runtime'],'bindings':bindings,'oracle_seconds':30,'actual_fits_authorized':False};(P/'inputs.json').write_text(json.dumps(out,indent=2)+'\n');print('N194 oracle-only paired jobs prepared, no target job.')
if __name__=='__main__':main()
