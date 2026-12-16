"""Independent eager schema, joint trace, controls, source and exploratory-scope audit."""
import hashlib,importlib.util,json,random
from collections import Counter,defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OLD=P.parent/'iv_lazy_columns'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
spec=importlib.util.spec_from_file_location('independent_n205_semantics',OLD/'check.py');col=importlib.util.module_from_spec(spec);spec.loader.exec_module(col)
assert sha(OLD/'check.py')==read(OLD/'audit.json')['checker_sha256']
sem=col.sem;stream=col.stream;pack=sem.pack

def degree_frames(n,T):
    E=lambda x,y:n*T+n+1+n*x+y;Z=lambda x:n*T+1+x
    for x in range(n):
        for y in range(n):
            for t in range(T-1):
                a=1+(t+1)*n+x;b=1+t*n+y
                yield [-E(x,y),-a,b]
                yield [-E(x,y),a,-b]
            yield [-E(x,y),-Z(x)]
            yield [-E(x,y),-Z(y)]
    for x in range(n):yield [Z(x)]+[E(x,y) for y in range(n)]
    for y in range(n):yield [Z(y)]+[E(x,y) for x in range(n)]

cache_meta={}
def degree_meta(n,T):
    if (n,T) not in cache_meta:
        h=hashlib.sha256();count=0
        for clause in degree_frames(n,T):h.update(pack(clause)+b'\n');count+=1
        cache_meta[n,T]=dict(degree_variables=n*n,degree_clauses=count,degree_sha256=h.hexdigest())
    return cache_meta[n,T]

def degree_truth(M,u,n):
    T=len(M);v=[False]*(n*T+n+n*n+1);L=[];R=[]
    for t,row in enumerate(M):
        for x in range(n):v[1+t*n+x]=bool(row>>x&1)
    for x in range(n):v[1+n*T+x]=x==u;L.append(tuple(M[t+1]>>x&1 for t in range(T-1)));R.append(tuple(M[t]>>x&1 for t in range(T-1)))
    for x in range(n):
        for y in range(n):v[n*T+n+1+n*x+y]=x!=u and y!=u and L[x]==R[y]
    for clause in degree_frames(n,T):assert any(v[abs(q)]==(q>0) for q in clause)

def query_check(e,index):assert e['query']==index and e['assumptions']==[] and 'head' not in e

def audit_trace(path,jobs,truths):
    info={};current=None;summaries=[];first=last=None;sample_query=sample_cut=sample_degree=None
    def finish():return dict(name=current['name'],queries_entered=entered,queries_returned=returned,candidates=candidates,cuts=cuts,heads=dict(heads),last_phase=phase,degree_seen=degree_seen)
    for e in stream(path,info):
        if first is None:first=e
        last=e;k=e['event']
        if k=='FORMULA_DONE':
            if current is not None:summaries.append(finish())
            current=jobs[e['name']];meta=sem.metadata(current);assert all(e[q]==v for q,v in meta.items());n=current['n'];T=max(map(len,current['rows']))-1;entered=returned=candidates=cuts=0;heads=Counter();phase='LOADING_DEGREE';degree_seen=False;candidate=None;last_query=None;cache={}
        elif k=='DEGREE_DONE':
            assert phase=='LOADING_DEGREE' and all(e[q]==v for q,v in sem.metadata(current).items());dm=degree_meta(n,T);assert all(e[q]==v for q,v in dm.items());cache={(x,y):n*T+n+1+n*x+y for x in range(n) for y in range(n)};nextvar=n*T+n+n*n;phase='READY';degree_seen=True
            if sample_degree is None:sample_degree=(e,n,T)
        elif k=='QUERY_ENTER':
            assert phase=='READY' and e['name']==current['name'];query_check(e,entered);entered+=1;last_query=e;phase='PENDING_NATIVE'
            if sample_query is None:sample_query=e
        elif k=='QUERY_RETURN':
            assert phase=='PENDING_NATIVE' and e['name']==current['name'] and e['query']==last_query['query'] and isinstance(e['sat'],bool);returned+=1;phase='PENDING_CANDIDATE' if e['sat'] else 'NATIVE_FALSE'
        elif k=='CANDIDATE':
            assert phase=='PENDING_CANDIDATE' and e['query']==last_query['query'] and e['iteration']==cuts;sem.master_holds(current,e['u'],e['rows']);candidate=e;candidates+=1;heads[e['u']]+=1;phase='PENDING_CUT_OR_MATCH'
            L={tuple(e['rows'][t+1]>>x&1 for t in range(T-1)) for x in range(n) if x!=e['u']};R={tuple(e['rows'][t]>>x&1 for t in range(T-1)) for x in range(n) if x!=e['u']};assert L==R
        elif k=='HALL_CUT':
            assert phase=='PENDING_CUT_OR_MATCH' and e['query']==last_query['query'] and len(e['S'])>=2 and len(e['N'])>=1;assert e['new_edges']==[] and e['link_clauses']==0 and e['link_sha256']==hashlib.sha256(b'').hexdigest();col.column_cut_check(current,candidate,e,cache,nextvar,truths.get(current['name']));cuts+=1;phase='READY'
            if sample_cut is None:sample_cut=(current,candidate,e,cache.copy(),nextvar,truths.get(current['name']))
    if current is not None:summaries.append(finish())
    assert first['event']=='WORKER_ENTER';return first,last,summaries,info['partial_bytes'],sample_query,sample_cut,sample_degree

def process_check(rec,src):
    if not rec['launched']:assert rec['status']=='UNKNOWN_ZERO_BUDGET' and rec['requested_seconds']==0;return
    assert rec['reaped'] and rec['communicate_timeout']==max(0,rec['requested_seconds']-(rec['after_launch_monotonic']-rec['start_monotonic'])) and abs(rec['elapsed']-(rec['end_monotonic']-rec['start_monotonic']))<1e-8
    for key in ('stdout','stderr'):assert sha(P/rec[key])==rec[key+'_sha256']
    info={};first=last=None;php=False
    for e in stream(P/rec['stdout'],info):
        if first is None:first=e
        last=e
        if e['event']=='SOLVE_ENTER' and e.get('name')=='php':assert e['assumptions']==[871];php=True
    assert first['event']=='WORKER_ENTER' and first['job_sha256']==src['jobs'][rec['name']]['sha256']
    for path,h in first['runtime'].items():assert sha(Path(path))==h
    if rec['status']=='UNKNOWN_TIMEOUT':assert rec['killed'] and rec['returncode']!=0 and rec['elapsed']>=rec['requested_seconds']
    else:assert rec['status']=='PROCESS_EXIT0' and rec['returncode']==0 and not rec['killed'] and last['event']=='END' and last['result_sha256']==rec['result_sha256']==sha(P/(rec['name']+'.result.json'))
    if rec['name']=='php':assert php

def controls_check(src,actual):
    bank=read(ROOT/'experiments/finnish_fixed_top/inputs.json');assert bank['actual_full_sha256']==hashlib.sha256(pack(actual)).hexdigest();pins=read(ROOT/'results/conditional_gap.json')['mask_fixed_indices'];checks=0
    for expected,ds in zip(bank['controls'][:2],src['datasets'][1:3]):
        assert expected['admitted'] and ds==dict(name=expected['name'],rows=expected['rows']);mapping=defaultdict(set)
        for name,row,other in zip(src['names'],actual,ds['rows']):
            perm=expected['permutations'][name];assert sorted(perm)==list(range(83)) and other==[perm[x] for x in row] and other[0]==row[0];cut=2*len(row)//3;assert Counter(row[:cut])==Counter(other[:cut]) and Counter(row[cut:])==Counter(other[cut:]) and all(row[t]==other[t] for t in pins[name]) and all(a!=b for a,b in zip(other,other[1:]))
            for a,b in zip(row,other):mapping[a].add(b)
            for u in range(83):
                a=sem.tokens(row,u,83);b=sem.tokens(other,u,83);assert Counter(a[:cut-1])==Counter(b[:cut-1]) and Counter(a[cut-1:])==Counter(b[cut-1:]) and all(a[t-1]==b[t-1] for t in pins[name] if t>0);checks+=1
        assert any(len(v)>1 for v in mapping.values())
    glob=src['datasets'][3];pi=read(ROOT/'experiments/iv_reserve_bounds/report.json')['global_permutation'];assert glob==dict(name='global',rows=[[pi[x] for x in row] for row in actual],pi=pi);assert checks==src['control_conditional_panel_checks']==1494;return checks

def diagnostic(rows,key):
    ok=total=0;first=None
    for m,row in enumerate(rows):
        for t,x in enumerate(sem.tokens(row,key['u'],83)):
            if t<2*len(row)//3-1:continue
            for _ in range(t):x=key['G'][x]
            good=x in key['A'];ok+=good;total+=1
            if not good and first is None:first=[m,t+1]
    return dict(suffix=[ok,total],first_suffix_failure_panel_fullpos=first)

def main():
    src=read(P/'inputs.json');r=read(P/'report.json');assert r['status']=='COMPLETE_N206' and r['inputs_sha256']==sha(P/'inputs.json') and r['producer_sha256']==sha(P/'run.py')
    for p,h in src['bindings'].items():assert sha(ROOT/p)==h
    for p,h in src['runtime'].items():assert sha(Path(p))==h
    for name,j in src['jobs'].items():assert sha(P/j['path'])==j['sha256']
    proof=read(P/'proof_audit.json');assert proof['status']=='PASS_INDEPENDENT_EAGER_DEGREE_FIXTURES' and proof['proof_sha256']==sha(P/'proof.json') and proof['checker_sha256']==sha(P/'check_proof.py');corpus=read(ROOT/'data/corpus.json');actual=[corpus['full'][n] for n in corpus['names']];lengths=list(map(len,actual));assert sum(lengths)==1036 and src['names']==corpus['names'] and src['datasets'][0]==dict(name='actual',rows=actual);controlchecks=controls_check(src,actual);truths={};body=0
    for i,s in enumerate(src['sources']):
        assert s['seed']==206001+i;sem.source_check(s,lengths);body+=sum(len(row)-1 for row in s['rows']);pi=list(range(83));random.Random(206101+i).shuffle(pi)
        for view in src['views'][2*i:2*i+2]:
            global_view='pi' in view
            if global_view:assert view['pi']==pi
            rows=[[pi[x] for x in row] for row in s['rows']] if global_view else s['rows'];assert rows==view['rows'];u=pi[s['u']] if global_view else s['u'];G=[None]*83
            for x,y in enumerate(s['G']):G[pi[x] if global_view else x]=pi[y] if global_view else y
            A={pi[x] if global_view else x for x in s['A']};state=list(range(83));M=[];T=max(2*len(row)//3-1 for row in rows)
            for t in range(T):M.append(sum(int(state[x] in A)<<x for x in range(83)));state=[G[x] for x in state]
            job=read(P/src['jobs'][view['name']]['path']);assert job==dict(mode='cipher',name=view['name'],n=83,cap=30,rows=[row[:2*len(row)//3] for row in rows]);sem.master_holds(job,u,M);degree_truth(M,u,83);truths[view['name']]=dict(u=u,rows=M)
    for ds in src['datasets']:assert read(P/src['jobs'][ds['name']]['path'])==dict(mode='cipher',name=ds['name'],n=83,cap=30,rows=[row[:2*len(row)//3] for row in ds['rows']])
    jobs={name:read(P/j['path']) for name,j in src['jobs'].items()};jobs.update({job['name']:job for job in jobs['batch']['tiny']});summaries=[];partial=0;qfixture=cfixture=dfixture=None;stages={}
    for rec in r['preflight']+r['records']:
        process_check(rec,src)
        if rec['name'] in ('batch',)+tuple(v['name'] for v in src['views']+src['datasets']):
            first,last,ss,pp,q,c,d=audit_trace(P/rec['stdout'],jobs,truths);summaries+=ss;partial+=pp;stages[rec['name']]=last['event'];qfixture=qfixture or q;cfixture=cfixture or c;dfixture=dfixture or d
    from validation import boolean_oracle,oracle,replay
    batch=read(P/'batch.result.json');j=jobs['batch'];assert batch['booleans']==[boolean_oracle(C) for C in j['booleans']] and batch['cards']==[sum(f['bits'][abs(v)-1]==(v>0) for v in f['lits'])<=f['bound'] for f in j['cards']];tiny_sat=0
    for job,key in zip(j['tiny'],batch['tiny']):
        exists=oracle(job['rows'],4,job['cap']);assert key['status'] in ('SAT','UNSAT_UNVERIFIED') and (key['status']=='SAT')==exists
        if exists:replay(job['rows'],4,job['cap'],key);tiny_sat+=1
    details=[];source_pass=[];contradiction=False;source_error=False;actual_witness=False
    for rec in r['records']:
        name=rec['name'];ss=next(s for s in summaries if s['name']==name);facts=dict(name=name,process_status=rec['status'],elapsed=rec['elapsed'],queries_entered=ss['queries_entered'],queries_returned=ss['queries_returned'],candidates=ss['candidates'],cuts=ss['cuts'],candidate_heads_observed=len(ss['heads']),last_stage=stages[name],last_phase=ss['last_phase'],degree_loaded=ss['degree_seen']);key=None
        if rec['status']=='PROCESS_EXIT0':
            key=read(P/(name+'.result.json'));facts['worker_result']=key['status'];facts['stats']=key['stats'];assert all(key[k]==v for k,v in sem.metadata(jobs[name]).items()) and all(key[k]==v for k,v in degree_meta(83,90).items())
            if key['status']=='SAT':assert replay(jobs[name]['rows'],83,30,key)==rec['prefix_replayed']==679;ds=next(v for v in src['views']+src['datasets'] if v['name']==name);diag=diagnostic(ds['rows'],key);assert diag==rec['frozen_diagnostic'];facts['frozen_diagnostic']=diag
            else:assert key['status'] in ('UNSAT_UNVERIFIED','UNKNOWN_QUERYCAP')
        else:assert rec['status'] in ('UNKNOWN_TIMEOUT','UNKNOWN_NONZERO_EXIT');facts['stats']='UNAVAILABLE'
        if name.startswith('source'):
            source_pass.append(key is not None and key['status']=='SAT');contradiction|=key is not None and key['status']=='UNSAT_UNVERIFIED';source_error|=rec['status']=='UNKNOWN_NONZERO_EXIT'
        if name=='actual':actual_witness=key is not None and key['status']=='SAT'
        details.append(facts)
    assert r['runtime_gate_passed'] and r['source_gate_passed']==(len(source_pass)==4 and all(source_pass)) and r['source_native_contradiction']==contradiction and r['source_process_error']==source_error;actual_allowed=not contradiction and not source_error;assert r['actual_admitted_exploratorily']==actual_allowed and r['actual_prefix_witness']==actual_witness and r['actual_scope']=='EXPLORATORY_SAT_CANDIDATE_ONLY_NOT_EXCLUSION_OR_VALIDATED_RECOVERY'
    executed=[f['name'] for f in details];assert executed[:4]==[v['name'] for v in src['views']]
    if actual_allowed:assert executed[4]=='actual'
    if actual_witness:assert executed[5:]==[d['name'] for d in src['datasets'][1:]]
    else:assert len(executed)==4+int(actual_allowed)
    assert r['unrun']==[d['name'] for d in src['views']+src['datasets'] if d['name'] not in executed]
    bad=dict(qfixture);bad['assumptions']=[1]
    try:query_check(bad,qfixture['query'])
    except AssertionError:pass
    else:raise AssertionError('bad joint query accepted')
    e,n,T=dfixture;bad=dict(e);bad['degree_sha256']='0'*64;assert any(bad[k]!=v for k,v in degree_meta(n,T).items())
    if cfixture is not None:
        job,candidate,event,cache,last,truth=cfixture;bad=dict(event);bad['clause']=event['clause'][:];bad['clause'][0]*=-1
        try:col.column_cut_check(job,candidate,bad,cache.copy(),last,truth)
        except AssertionError:pass
        else:raise AssertionError('bad guard accepted')
    out=dict(status='PASS_EAGER_DEGREE_EXPLORATORY_PROBE_AUDIT',source_body_cells=body,control_conditional_panel_checks=controlchecks,degree_full=degree_meta(83,90),full_named_variables=83*90+83+83*83,proof_key_cases=proof['key_cases'],runtime_batch=dict(booleans=64,cards=128,tiny_sat=tiny_sat,tiny_oracle_unsat=32-tiny_sat),all_trace_queries=sum(s['queries_entered'] for s in summaries),all_trace_candidates=sum(s['candidates'] for s in summaries),all_trace_cuts=sum(s['cuts'] for s in summaries),incomplete_final_bytes=partial,jobs=details,report_sha256=sha(P/'report.json'),checker_sha256=sha(Path(__file__)),scope='Actual SAT-candidate exploration explicitly allowed after UNKNOWN source fits; no failed-gate rescue, native-negative exclusion or language/key claim.')
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
