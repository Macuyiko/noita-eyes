"""Independent whole-column link/cut audit with unchanged fair-query checks."""
import hashlib,importlib.util,json,random
from collections import Counter,defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OLD=P.parent/'iv_lazy_hall'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
spec=importlib.util.spec_from_file_location('independent_n203_semantics',OLD/'check.py');sem=importlib.util.module_from_spec(spec);spec.loader.exec_module(sem)
assert sha(OLD/'check.py')==read(OLD/'audit.json')['checker_sha256']

def stream(path,info):
    info['partial_bytes']=0
    with path.open('rb') as f:
        for line in f:
            if not line.endswith(b'\n'):assert not f.read();info['partial_bytes']=len(line);break
            yield json.loads(line)

def query_check(e,n,T,active,pointer,index):
    expected=next((pointer+j)%n for j in range(n) if (pointer+j)%n in active)
    assert e['query']==index and e['head']==expected and e['assumptions']==[1+T*n+expected]
    return (expected+1)%n

def column_cut_check(job,candidate,event,cache,nextvar,truth):
    n=job['n'];rows=candidate['rows'];u=candidate['u'];T=len(rows);assert event['iteration']==candidate['iteration'] and event['u']==u;cols=[0]*n
    for t,row in enumerate(rows):
        while row:
            bit=row&-row;cols[bit.bit_length()-1]|=1<<t;row-=bit
    mask=(1<<(T-1))-1;left=defaultdict(list);right=defaultdict(list)
    for x in range(n):
        if x!=u:left[cols[x]>>1].append(x);right[cols[x]&mask].append(x)
    sig=min(s for s in left if len(left[s])>len(right[s]));S=left[sig];N=right[sig];assert event['S']==S and event['N']==N and event['signature']==sig;new=[];ids=[];h=hashlib.sha256();link_count=0;escaping=[]
    for x in S:
        for y in range(n):
            if y==u or y in N:continue
            assert (cols[x]>>1)!=(cols[y]&mask);escaping.append((x,y))
            if (x,y) not in cache:
                nextvar+=1;cache[x,y]=nextvar;new.append([x,y,nextvar])
                for t in range(T-1):
                    a=1+(t+1)*n+x;b=1+t*n+y
                    for clause in ([-nextvar,-a,b],[-nextvar,a,-b]):h.update(sem.pack(clause)+b'\n');link_count+=1
            ids.append(cache[x,y])
    assert event['new_edges']==new and event['link_clauses']==link_count and event['link_sha256']==h.hexdigest() and event['clause']==[-(1+n*T+u)]+sorted(set(ids));assert nextvar<=n*T+n+n*n
    if truth is not None and u==truth['u']:assert any(all((truth['rows'][t+1]>>x&1)==(truth['rows'][t]>>y&1) for t in range(T-1)) for x,y in escaping)
    return nextvar

def audit_trace(path,jobs,truths):
    info={};summaries=[];current=None;sample_cut=sample_query=None;first=last=None
    def summary():
        return dict(name=current['name'],queries_entered=entered,queries_returned=returned,candidates=candidates,cuts=cuts,variables_after_complete_cuts=nextvar,new_link_clauses=linkclauses,heads=dict(heads),returns=dict(answers),retired=sorted(retired),last_phase=phase,last_query=lastquery)
    for e in stream(path,info):
        if first is None:first=e
        last=e;kind=e['event']
        if kind=='FORMULA_DONE':
            if current is not None:summaries.append(summary())
            current=jobs[e['name']];meta=sem.metadata(current);assert all(e[k]==v for k,v in meta.items());n=current['n'];T=max(map(len,current['rows']))-1;active=set(range(n));retired=set();pointer=0;entered=returned=candidates=cuts=linkclauses=0;cache={};nextvar=meta['base_variables'];heads=Counter();answers=Counter();phase='READY';lastquery=None;candidate=None
        elif kind=='QUERY_ENTER':
            assert current is not None and phase=='READY';oldpointer=pointer;pointer=query_check(e,n,T,active,pointer,entered);heads[e['head']]+=1;lastquery=e;entered+=1;phase='PENDING_NATIVE'
            if sample_query is None:sample_query=(e,n,T,active.copy(),oldpointer,entered-1)
        elif kind=='QUERY_RETURN':
            assert phase=='PENDING_NATIVE' and e['query']==lastquery['query'] and e['head']==lastquery['head'] and isinstance(e['sat'],bool);returned+=1;answers[str(e['sat'])]+=1
            if e['sat']:phase='PENDING_CANDIDATE'
            else:active.remove(e['head']);retired.add(e['head']);phase='READY'
        elif kind=='CANDIDATE':
            assert phase=='PENDING_CANDIDATE' and e['query']==lastquery['query'] and e['u']==lastquery['head'] and e['iteration']==cuts;sem.master_holds(current,e['u'],e['rows']);candidate=e;candidates+=1;phase='PENDING_CUT_OR_MATCH'
        elif kind=='HALL_CUT':
            assert phase=='PENDING_CUT_OR_MATCH' and e['query']==lastquery['query'];before=cache.copy() if sample_cut is None and e['new_edges'] else None;oldvar=nextvar;nextvar=column_cut_check(current,candidate,e,cache,nextvar,truths.get(current['name']));cuts+=1;linkclauses+=e['link_clauses'];phase='READY'
            if before is not None:sample_cut=(current,candidate,e,before,oldvar,truths.get(current['name']))
    if current is not None:summaries.append(summary())
    assert first is not None and first['event']=='WORKER_ENTER'
    return first,last,summaries,info['partial_bytes'],sample_query,sample_cut

def process_check(rec,src):
    if not rec['launched']:assert rec['status']=='UNKNOWN_ZERO_BUDGET' and rec['requested_seconds']==0;return
    assert rec['reaped'] and rec['communicate_timeout']==max(0,rec['requested_seconds']-(rec['after_launch_monotonic']-rec['start_monotonic'])) and abs(rec['elapsed']-(rec['end_monotonic']-rec['start_monotonic']))<1e-8
    for key in ('stdout','stderr'):assert sha(P/rec[key])==rec[key+'_sha256']
    info={};first=last=None;php_enter=False
    for e in stream(P/rec['stdout'],info):
        if first is None:first=e
        last=e
        if e['event']=='SOLVE_ENTER' and e.get('name')=='php':assert e['assumptions']==[871];php_enter=True
    assert first['event']=='WORKER_ENTER' and first['job_sha256']==src['jobs'][rec['name']]['sha256']
    for path,h in first['runtime'].items():assert sha(Path(path))==h
    if rec['status']=='UNKNOWN_TIMEOUT':assert rec['killed'] and rec['returncode']!=0 and rec['elapsed']>=rec['requested_seconds']
    else:assert rec['status']=='PROCESS_EXIT0' and rec['returncode']==0 and not rec['killed'] and last['event']=='END' and last['result_sha256']==rec['result_sha256']==sha(P/(rec['name']+'.result.json'))
    if rec['name']=='php':assert php_enter

def main():
    src=read(P/'inputs.json');r=read(P/'report.json');assert r['status']=='COMPLETE_N205' and r['inputs_sha256']==sha(P/'inputs.json') and r['producer_sha256']==sha(P/'run.py')
    for p,h in src['bindings'].items():assert sha(ROOT/p)==h
    for p,h in src['runtime'].items():assert sha(Path(p))==h
    for name,j in src['jobs'].items():assert sha(P/j['path'])==j['sha256']
    for name in ('model.py','process.py','validation.py'):assert (P/name).read_bytes()==(OLD/name).read_bytes()
    proof=read(P/'proof_audit.json');assert proof['status']=='PASS_INDEPENDENT_WHOLE_COLUMN_HALL_FIXTURES' and proof['proof_sha256']==sha(P/'proof.json') and proof['checker_sha256']==sha(P/'check_proof.py')
    corpus=read(ROOT/'data/corpus.json');lengths=[len(corpus['full'][n]) for n in corpus['names']];assert sum(lengths)==1036;truths={};body=0
    for i,s in enumerate(src['sources']):
        assert s['seed']==205001+i;sem.source_check(s,lengths);body+=sum(len(row)-1 for row in s['rows']);pi=list(range(83));random.Random(205101+i).shuffle(pi)
        for view in src['views'][2*i:2*i+2]:
            global_view='pi' in view
            if global_view:assert view['pi']==pi
            rows=[[pi[x] for x in row] for row in s['rows']] if global_view else s['rows'];assert view['rows']==rows;job=read(P/src['jobs'][view['name']]['path']);assert job==dict(mode='cipher',name=view['name'],n=83,cap=30,rows=[row[:2*len(row)//3] for row in rows]);u=pi[s['u']] if global_view else s['u'];G=[None]*83
            for x,y in enumerate(s['G']):G[pi[x] if global_view else x]=pi[y] if global_view else y
            A={pi[x] if global_view else x for x in s['A']};state=list(range(83));M=[]
            for t in range(max(map(len,job['rows']))-1):M.append(sum(int(state[x] in A)<<x for x in range(83)));state=[G[x] for x in state]
            sem.master_holds(job,u,M);truths[view['name']]=dict(u=u,rows=M)
    jobs={name:read(P/j['path']) for name,j in src['jobs'].items()};jobs.update({job['name']:job for job in jobs['batch']['tiny']});summaries=[];partial=0;first_query=first_cut=None;last_stages={}
    for rec in r['preflight']+r['records']:
        process_check(rec,src)
        if rec['name'] in ('batch','source0','source0_global','source1','source1_global'):
            first,last,ss,pp,q,c=audit_trace(P/rec['stdout'],jobs,truths);summaries+=ss;partial+=pp;last_stages[rec['name']]=last['event']
            if first_query is None:first_query=q
            if first_cut is None:first_cut=c
    # Reused independent literal key/oracle helpers, byte-bound above.
    from validation import boolean_oracle,oracle,replay,tokens
    batch=read(P/'batch.result.json');j=jobs['batch'];assert batch['booleans']==[boolean_oracle(C) for C in j['booleans']] and batch['cards']==[sum(f['bits'][abs(v)-1]==(v>0) for v in f['lits'])<=f['bound'] for f in j['cards']];tiny_sat=0
    for job,key in zip(j['tiny'],batch['tiny']):
        exists=oracle(job['rows'],4,job['cap']);assert key['status'] in ('SAT','UNSAT_UNVERIFIED') and (key['status']=='SAT')==exists
        if exists:replay(job['rows'],4,job['cap'],key);tiny_sat+=1
    full=[];anysat=False
    for rec in r['records']:
        ss=next(s for s in summaries if s['name']==rec['name']);name=rec['name'];facts=dict(name=name,process_status=rec['status'],elapsed=rec['elapsed'],queries_entered=ss['queries_entered'],queries_returned=ss['queries_returned'],candidates=ss['candidates'],cuts=ss['cuts'],variables_after_complete_cuts=ss['variables_after_complete_cuts'],new_link_clauses=ss['new_link_clauses'],heads_visited=len(ss['heads']),true_head_queries=ss['heads'].get(truths[name]['u'],0),retired=ss['retired'],last_phase=ss['last_phase'],last_stage=last_stages[name])
        assert ss['queries_entered']<=50000 and truths[name]['u'] not in ss['retired']
        if rec['status']=='PROCESS_EXIT0':
            key=read(P/(name+'.result.json'));facts['worker_result']=key['status'];facts['stats']=key['stats']
            if key['status']=='SAT':
                replay(jobs[name]['rows'],83,30,key);anysat=True;view=next(v for v in src['views'] if v['name']==name);ok=total=0
                for raw in view['rows']:
                    for t,x in enumerate(tokens(raw,key['u'],83)):
                        if t<2*len(raw)//3-1:continue
                        for _ in range(t):x=key['G'][x]
                        total+=1;ok+=x in key['A']
                facts['suffix']=[ok,total]
            else:assert key['status'] in ('UNKNOWN_QUERYCAP','UNSAT_UNVERIFIED')
        else:assert rec['status']=='UNKNOWN_TIMEOUT';facts['stats']='UNAVAILABLE'
        full.append(facts)
    assert r['runtime_gate_passed'] and len(full)==4 and r['actual_jobs']=='UNRUN_REQUIRES_SEPARATE_PROTOCOL'
    # Real schedule/assumption and guarded-cut damage checks.
    e,n,T,active,pointer,index=first_query
    for which in ('schedule','assumption'):
        bad=dict(e)
        if which=='schedule':bad['head']=(bad['head']+1)%n
        else:bad['assumptions']=[bad['assumptions'][0]+1]
        try:query_check(bad,n,T,active,pointer,index)
        except AssertionError:pass
        else:raise AssertionError('bad query admitted')
    job,candidate,event,cache,last,truth=first_cut;bad=dict(event);bad['clause']=event['clause'][:];bad['clause'][0]*=-1
    try:column_cut_check(job,candidate,bad,cache.copy(),last,truth)
    except AssertionError:pass
    else:raise AssertionError('bad guard admitted')
    bad=dict(event);bad['link_sha256']='0'*64
    try:column_cut_check(job,candidate,bad,cache.copy(),last,truth)
    except AssertionError:pass
    else:raise AssertionError('bad link stream admitted')
    out=dict(status='PASS_WHOLE_COLUMN_LAZY_HALL_AUDIT',source_body_cells=body,fresh_proof_cuts=proof['cuts'],runtime_batch=dict(booleans=64,cards=128,tiny_sat=tiny_sat,tiny_oracle_unsat=32-tiny_sat),all_trace_queries=sum(s['queries_entered'] for s in summaries),all_trace_candidates=sum(s['candidates'] for s in summaries),all_trace_cuts=sum(s['cuts'] for s in summaries),all_new_link_clauses=sum(s['new_link_clauses'] for s in summaries),incomplete_final_bytes=partial,negative_checks=dict(schedule=1,assumption=1,guard=1,link_hash=1),full_jobs=full,report_sha256=sha(P/'report.json'),checker_sha256=sha(Path(__file__)),scope='Fresh joint whole-column fair-head capability only; UNKNOWN/native unproved head retirement not cipher exclusion, no actual fits.')
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
