"""Independent master/trace/Hall-cut/process/source audit; no solver imports."""
import hashlib,itertools,json,random
from collections import Counter,defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pack=lambda x:json.dumps(x,separators=(',',':')).encode()
read=lambda p:json.loads(p.read_text())

def tokens(raw,u,n):
    owner=[None if x==u else x for x in range(n)];current=u;out=[]
    for i,c in enumerate(raw):
        if i:assert c!=current and owner[c] is not None;out.append(owner[c])
        owner[current],owner[c]=owner[c],None;current=c
    return out

def base_frames(job):
    n=job['n'];T=max(map(len,job['rows']))-1;cap=job['cap'];Z=[T*n+1+x for x in range(n)];yield ['clause',Z];yield ['atmost',Z,1]
    for u in range(n):
        for t in range(T):yield ['clause',[-Z[u],-(1+t*n+u)]]
    for t in range(T):
        ids=list(range(1+t*n,1+(t+1)*n));yield ['atmost',ids,cap];yield ['atmost',[-x for x in ids],n-cap]
    for u in range(n):
        for raw in job['rows']:
            for t,x in enumerate(tokens(raw,u,n)):yield ['clause',[-Z[u],1+t*n+x]]

def metadata(job):
    h=hashlib.sha256();clauses=cards=0
    for frame in base_frames(job):h.update(pack(frame)+b'\n');clauses+=frame[0]=='clause';cards+=frame[0]=='atmost'
    return dict(name=job['name'],base_variables=job['n']*(max(map(len,job['rows']))),base_clauses=clauses,base_cards=cards,base_sha256=h.hexdigest())

def source_check(s,lengths):
    rng=random.Random(s['seed']);C=list(range(83));rng.shuffle(C);R=list(range(82));rng.shuffle(R);S=sorted(rng.sample(range(82),30));assert [C,R,S]==[s['C'],s['R'],s['S']];assert hashlib.sha256(pack([C,R,S])).hexdigest()==s['key_sha256'];G=list(range(83))
    for j,x in enumerate(C[1:]):G[x]=C[1+R[j]]
    assert G==s['G'] and s['u']==C[0] and s['A']==sorted(C[1+j] for j in S)
    for N,raw,selected in zip(lengths,s['rows'],s['selected']):
        h=rng.randrange(83);ss=[rng.choice(S) for _ in range(N-1)];assert ss==selected;positions={x:j for j,x in enumerate(C)}
        def swap(c):
            top=next(x for x,p in positions.items() if p==0);positions[top],positions[c]=positions[c],0
        swap(h);emitted=[h]
        for p in ss:
            c=next(x for x,j in positions.items() if j==p+1);emitted.append(c);swap(c);positions={x:(0 if j==0 else 1+R[j-1]) for x,j in positions.items()}
        assert emitted==raw

def master_holds(job,u,rows):
    n=job['n'];assert len(rows)==max(map(len,job['rows']))-1 and 0<=u<n
    assert all(0<=r<1<<n and r.bit_count()==job['cap'] and not(r>>u&1) for r in rows)
    for raw in job['rows']:
        for t,x in enumerate(tokens(raw,u,n)):assert rows[t]>>x&1

def cut_check(job,candidate,event,cache,nextvar,truth):
    n=job['n'];rows=candidate['rows'];u=candidate['u'];T=len(rows);assert event['iteration']==candidate['iteration'] and event['u']==u;cols=[0]*n
    for t,r in enumerate(rows):
        while r:
            bit=r&-r;cols[bit.bit_length()-1]|=1<<t;r-=bit
    mask=(1<<(T-1))-1;L=defaultdict(list);R=defaultdict(list)
    for x in range(n):
        if x!=u:L[cols[x]>>1].append(x);R[cols[x]&mask].append(x)
    sig=min(s for s in L if len(L[s])>len(R[s]));S=L[sig];N=R[sig];assert event['S']==S and event['N']==N and event['signature']==sig;witness=[];new=[];ids=[]
    for x in S:
        for y in range(n):
            if y==u or y in N:continue
            diff=(cols[x]>>1)^(cols[y]&mask);assert diff;t=(diff&-diff).bit_length()-1;a=1+(t+1)*n+x;b=1+t*n+y;a,b=min(a,b),max(a,b);witness.append([x,y,t,a,b])
            if (a,b) not in cache:nextvar+=1;cache[a,b]=nextvar;new.append([a,b,nextvar])
            ids.append(cache[a,b])
    assert event['witnesses']==witness and event['new_equalities']==new and event['clause']==[-(n*T+1+u)]+sorted(set(ids))
    if truth is not None and u==truth['u']:assert any((truth['rows'][t+1]>>x&1)==(truth['rows'][t]>>y&1) for x,y,t,a,b in witness)
    return nextvar

def audit_trace(path,jobs,truths):
    raw=path.read_text();lines=raw.splitlines();events=[];partial=0
    for j,line in enumerate(lines):
        try:events.append(json.loads(line))
        except json.JSONDecodeError:assert j==len(lines)-1 and not raw.endswith('\n');partial+=1
    assert events[0]['event']=='WORKER_ENTER';summaries=[];current=candidate=None;sample=None
    for e in events:
        if e['event']=='FORMULA_DONE':
            if current is not None:summaries.append(dict(name=current['name'],cuts=cutcount,candidates=ncandidates,variables=nextvar,heads=dict(heads)))
            current=jobs[e['name']];meta=metadata(current);assert all(e[k]==v for k,v in meta.items());cache={};nextvar=meta['base_variables'];cutcount=ncandidates=0;heads=Counter()
        elif e['event']=='CANDIDATE':
            assert current is not None and e['iteration']==cutcount;master_holds(current,e['u'],e['rows']);candidate=e;ncandidates+=1;heads[e['u']]+=1
        elif e['event']=='HALL_CUT':
            assert candidate is not None;before=cache.copy();oldvar=nextvar;nextvar=cut_check(current,candidate,e,cache,nextvar,truths.get(current['name']));cutcount+=1
            if sample is None and e['new_equalities']:sample=(current,candidate,e,before,oldvar,truths.get(current['name']))
    if current is not None:summaries.append(dict(name=current['name'],cuts=cutcount,candidates=ncandidates,variables=nextvar,heads=dict(heads)))
    return events,summaries,partial,sample

def process_check(rec,src):
    name=rec['name']
    if not rec['launched']:assert rec['requested_seconds']==0 and rec['status']=='UNKNOWN_ZERO_BUDGET';return []
    assert rec['reaped'] and rec['communicate_timeout']==max(0,rec['requested_seconds']-(rec['after_launch_monotonic']-rec['start_monotonic']))
    assert abs(rec['elapsed']-(rec['end_monotonic']-rec['start_monotonic']))<1e-8
    for field in ('stdout','stderr'):assert sha(P/rec[field])==rec[field+'_sha256']
    events=[json.loads(s) for s in (P/rec['stdout']).read_text().splitlines()];assert events[0]['event']=='WORKER_ENTER' and events[0]['job_sha256']==src['jobs'][name]['sha256']
    for path,h in events[0]['runtime'].items():assert sha(Path(path))==h
    if rec['status']=='UNKNOWN_TIMEOUT':assert rec['killed'] and rec['returncode']!=0 and rec['elapsed']>=rec['requested_seconds']
    else:
        assert rec['status']=='PROCESS_EXIT0' and not rec['killed'] and rec['returncode']==0 and events[-1]['event']=='END';assert events[-1]['result_sha256']==rec['result_sha256']==sha(P/(name+'.result.json'))
    return events

def main():
    src=read(P/'inputs.json');r=read(P/'report.json');assert r['inputs_sha256']==sha(P/'inputs.json') and r['producer_sha256']==sha(P/'run.py')
    for p,h in src['bindings'].items():assert sha(ROOT/p)==h
    for p,h in src['runtime'].items():assert sha(Path(p))==h
    for name,j in src['jobs'].items():assert sha(P/j['path'])==j['sha256']
    assert (P/'process.py').read_bytes()==(ROOT/'experiments/iv_native_cardinality/process.py').read_bytes()
    proof=read(P/'proof_audit.json');assert proof['status']=='PASS_INDEPENDENT_LAZY_HALL_CUT_FIXTURES' and proof['proof_sha256']==sha(P/'proof.json') and proof['checker_sha256']==sha(P/'check_proof.py')
    corpus=read(ROOT/'data/corpus.json');lengths=[len(corpus['full'][n]) for n in corpus['names']];assert sum(lengths)==1036;truths={};source_cells=0
    for i,s in enumerate(src['sources']):
        source_check(s,lengths);source_cells+=sum(len(row)-1 for row in s['rows']);pi=list(range(83));random.Random(203101+i).shuffle(pi)
        for v in src['views'][2*i:2*i+2]:
            isglobal='pi' in v;rows=[[pi[x] for x in row] for row in s['rows']] if isglobal else s['rows'];assert v['rows']==rows
            if isglobal:assert v['pi']==pi
            u=pi[s['u']] if isglobal else s['u'];G=[None]*83
            for x,y in enumerate(s['G']):G[pi[x] if isglobal else x]=pi[y] if isglobal else y
            A=[pi[x] if isglobal else x for x in s['A']];job=read(P/src['jobs'][v['name']]['path']);assert job==dict(mode='cipher',name=v['name'],n=83,cap=30,rows=[row[:2*len(row)//3] for row in rows]);M=[];state=list(range(83))
            for t in range(max(map(len,job['rows']))-1):M.append(sum(int(state[x] in A)<<x for x in range(83)));state=[G[x] for x in state]
            master_holds(job,u,M);truths[v['name']]=dict(u=u,rows=M)
    jobs={name:read(P/j['path']) for name,j in src['jobs'].items()};jobs.update({j['name']:j for j in jobs['batch']['tiny']});summaries=[];negative=None;partial_lines=0
    for rec in r['preflight']+r['records']:
        events=process_check(rec,src)
        if rec['name'] in ('batch','source0','source0_global','source1','source1_global'):
            ev,ss,pp,sample=audit_trace(P/rec['stdout'],jobs,truths);summaries+=ss;partial_lines+=pp
            if negative is None:negative=sample
        if rec['name'] in ('spin','php'):assert rec['status']=='UNKNOWN_TIMEOUT' and any(e['event']=='SOLVE_ENTER' for e in events) if rec['name']=='php' else rec['status']=='UNKNOWN_TIMEOUT'
    # Runtime batch independently checked by exhaustive scalar predicates and tiny oracle.
    from validation import boolean_oracle,oracle,replay
    batch=read(P/'batch.result.json');assert batch['booleans']==[boolean_oracle(C) for C in jobs['batch']['booleans']];assert batch['cards']==[sum(f['bits'][abs(v)-1]==(v>0) for v in f['lits'])<=f['bound'] for f in jobs['batch']['cards']];sat_tiny=0
    for job,key in zip(jobs['batch']['tiny'],batch['tiny']):
        exists=oracle(job['rows'],4,job['cap']);assert (key['status']=='SAT')==exists
        if exists:replay(job['rows'],4,job['cap'],key);sat_tiny+=1
    full=[]
    for rec in r['records']:
        key=read(P/(rec['name']+'.result.json'));ss=next(s for s in summaries if s['name']==rec['name']);assert key['status']=='UNKNOWN_ITERATIONCAP' and key['cuts']==ss['cuts']==ss['candidates']==5000 and key['variables']==ss['variables'];meta=metadata(jobs[rec['name']]);assert all(key[k]==v for k,v in meta.items());full.append(dict(name=rec['name'],cuts=ss['cuts'],variables=ss['variables'],elapsed=rec['elapsed'],heads_visited=len(ss['heads']),true_head_candidates=ss['heads'].get(truths[rec['name']]['u'],0),base=meta))
    assert r['runtime_gate_passed'] and not r['source_gate_passed'] and len(full)==4 and not r['unrun_sources'] and r['actual_jobs']=='UNRUN_REQUIRES_SEPARATE_PROTOCOL'
    job,candidate,event,cache,last,truth=negative
    for field in ('guard','equality'):
        bad=dict(event)
        if field=='guard':bad['clause']=event['clause'][:];bad['clause'][0]*=-1
        else:bad['new_equalities']=[a[:] for a in event['new_equalities']];bad['new_equalities'][0][2]+=1
        try:cut_check(job,candidate,bad,cache.copy(),last,truth)
        except AssertionError:pass
        else:raise AssertionError('damaged Hall record accepted')
    bad=dict(src['sources'][0]);bad['A']=[]
    try:source_check(bad,lengths)
    except AssertionError:pass
    else:raise AssertionError('damaged source admitted')
    assert sha(P/src['jobs']['source0']['path'])!='0'*64
    out=dict(status='PASS_LAZY_HALL_JOINT_GATE_FAILURE_AUDIT',source_body_cells=source_cells,proof_cuts=proof['cuts'],runtime_batch=dict(booleans=64,cards=128,tiny_sat=sat_tiny,tiny_oracle_unsat=32-sat_tiny),complete_trace_candidates=sum(s['candidates'] for s in summaries),complete_trace_cuts=sum(s['cuts'] for s in summaries),partial_trace_lines=partial_lines,full_jobs=full,negative_checks=dict(guard=1,equality=1,source=1,job_hash_inequality=1),report_sha256=sha(P/'report.json'),checker_sha256=sha(Path(__file__)),scope='All4fresh source UNKNOWN at5000cuts before120s wall, not exclusion; no actual jobs or recovered key.')
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
