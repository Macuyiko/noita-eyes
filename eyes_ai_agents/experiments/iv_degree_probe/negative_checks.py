"""Real degree/job/trace rejection plus explicit synthetic Hall-guard fixture."""
import copy,importlib.util,json
from pathlib import Path
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('independent_n206_check',P/'check.py');audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
src=audit.read(P/'inputs.json');r=audit.read(P/'report.json');receipt=audit.read(P/'audit.json');assert receipt['report_sha256']==audit.sha(P/'report.json') and receipt['checker_sha256']==audit.sha(P/'check.py');rec=r['records'][0]
bad=dict(rec);bad['stdout_sha256']='0'*64
try:audit.process_check(bad,src)
except AssertionError:pass
else:raise AssertionError('bad trace receipt admitted')
badsrc=copy.deepcopy(src);badsrc['jobs'][rec['name']]['sha256']='0'*64
try:audit.process_check(rec,badsrc)
except AssertionError:pass
else:raise AssertionError('wrong job admitted')
events=[];info={}
for event in audit.stream(P/rec['stdout'],info):
    events.append(event)
    if event['event']=='DEGREE_DONE':break
assert events[-1]['event']=='DEGREE_DONE';events[-1]=dict(events[-1]);events[-1]['degree_sha256']='0'*64;fixture=P/'damaged_degree_fixture.jsonl';fixture.write_text(''.join(json.dumps(e)+'\n' for e in events));jobs={rec['name']:audit.read(P/src['jobs'][rec['name']]['path'])}
try:audit.audit_trace(fixture,jobs,{})
except AssertionError:pass
else:raise AssertionError('bad eager clause stream admitted')
# No real Hall cuts occurred. Exercise the guard against the exact n7 proof table.
n=7;T=3;u=6;M=[44,22,19];S=[3,5];N=[0];cache={(x,y):n*T+n+1+n*x+y for x in range(n) for y in range(n)};last=n*T+n+n*n;ids=sorted({cache[x,y] for x in S for y in range(n) if y!=u and y not in N});candidate=dict(iteration=0,u=u,rows=M);event=dict(iteration=0,u=u,S=S,N=N,signature=0,new_edges=[],link_clauses=0,link_sha256=audit.hashlib.sha256(b'').hexdigest(),clause=[-(1+n*T+u)]+ids);job=dict(n=n)
audit.col.column_cut_check(job,candidate,event,cache.copy(),last,None);bad=dict(event);bad['clause']=event['clause'][:];bad['clause'][0]*=-1
try:audit.col.column_cut_check(job,candidate,bad,cache.copy(),last,None)
except AssertionError:pass
else:raise AssertionError('bad synthetic Hall guard admitted')
out=dict(status='PASS_EAGER_DEGREE_NEGATIVE_AUDIT',trace_receipt_rejections=1,job_identity_rejections=1,degree_trace_rejections=1,synthetic_guard_rejections=1,guard_scope='Explicit n7 degree-feasible/nonmatching proof table; no real full/batch Hall cuts existed',report_sha256=audit.sha(P/'report.json'),audit_sha256=audit.sha(P/'audit.json'),checker_sha256=audit.sha(P/'check.py'),script_sha256=audit.sha(Path(__file__)),fixture_sha256=audit.sha(fixture));(P/'negative_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
