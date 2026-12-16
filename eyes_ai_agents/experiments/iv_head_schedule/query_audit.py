"""Independent scheduling/assumption receipt checks, no native solver imports."""
import itertools
from independent_schema import Schema,tokens

def order(n,queries,final_status,head=None):
    active=set(range(n)) if head is None else {head};roundno=1;expected=min(active);sat=False;previous=None
    for index,q in enumerate(queries):
        assert not sat and active and q['head']==expected and q['round']==roundno and q['requested_quantum']==256 and q['result'] in (True,False,None)
        assert q['elapsed']>=0 and q['before'].keys()==q['after'].keys() and all(q['after'][k]>=q['before'][k] for k in q['before'])
        if previous is not None:assert q['before']==previous
        previous=q['after'];answer=q['result']
        if answer is True:sat=True;assert index==len(queries)-1
        elif answer is False:active.remove(expected)
        if not sat and active:
            larger=sorted(x for x in active if x>expected)
            if larger:expected=larger[0]
            else:expected=min(active);roundno+=1
    if final_status=='SAT':assert sat
    elif final_status=='UNSAT_UNVERIFIED':assert not active and not sat
    else:assert final_status=='UNKNOWN' and not sat
    return active

def fixed_exists(rows,n,cap,u):
    labels=sorted(set(range(n))-{u});streams=[tokens(row,u,n) for row in rows]
    for permutation in itertools.permutations(labels):
        G=list(range(n))
        for x,y in zip(labels,permutation):G[x]=y
        required=set()
        for stream in streams:
            for t,x in enumerate(stream):
                for _ in range(t):x=G[x]
                required.add(x)
        if len(required)<=cap:return True
    return False

def check_queries(job,result,events):
    queries=result['queries'];n=job['n'];S=Schema(n,max(map(len,job['rows']))-2,job['cap']);head=job.get('head');order(n,queries,result['status'],head)
    starts=[e for e in events if e['event']=='QUERY_START' and e['name']==job['name']];ends=[e for e in events if e['event']=='QUERY_END' and e['name']==job['name']];assert len(starts)==len(ends)==len(queries)
    for q,start,end in zip(queries,starts,ends):
        assert q['assumption']==S.z[q['head']] and all(start[k]==q[k] for k in ('round','head','assumption','requested_quantum','before')) and all(end[k]==v for k,v in q.items()) and start['time']<=end['time']
        if n<=4 and q['result'] is not None:assert q['result']==fixed_exists(job['rows'],n,job['cap'],q['head'])
    if result['status']=='SAT':assert result['u']==result['selected_head']==queries[-1]['head']
    else:assert result['selected_head'] is None
    return len(queries)
