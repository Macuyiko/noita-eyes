"""Exact coupled bag-pool partition DFS, no language or suffix inputs."""
import time
class Limit(Exception):pass
class Found(Exception):
    def __init__(self,pools):self.pools=pools
def phases(rows,pool):
    L=len(pool);answer=[]
    for row in rows:
        stream=[v for v in row if v in pool];ok=[]
        for t in range(L):
            blocks=([stream[:t]] if t else [])+[stream[i:i+L] for i in range(t,len(stream),L)]
            if all(len(b)==len(set(b)) for b in blocks):ok.append(t)
        answer.append(ok)
    return answer
def solve(rows,n,cap,limits):
    start=time.monotonic();queries=0;new=0;states=0;cache={1<<v:True for v in range(n)};nodes=[];pairbad=[0]*n
    def valid(mask):
        nonlocal queries,new
        if queries>=limits['queries']:raise Limit('QUERY_CAP')
        queries+=1
        if mask not in cache:
            if new>=limits['new_predicates']:raise Limit('PREDICATE_CAP')
            new+=1;cache[mask]=all(phases(rows,{v for v in range(n) if mask>>v&1}))
        return cache[mask]
    def dfs(remaining,pools):
        nonlocal states
        if states>=limits['states']:raise Limit('STATE_CAP')
        if time.monotonic()-start>=limits['seconds']:raise Limit('TIME_SAFETY')
        states+=1
        if not remaining:raise Found(pools)
        best=None
        for v in range(n):
            if not remaining>>v&1:continue
            options=[i for i,p in enumerate(pools) if not pairbad[v]&p and valid(p|(1<<v))]
            score=(len(options),-pairbad[v].bit_count(),v)
            if best is None or score<best[0]:best=(score,v,options)
        _,v,options=best;options.sort(key=lambda i:(-pools[i].bit_count(),i))
        if len(pools)<cap:options.append(len(pools))
        children=[]
        for i in options:
            out=list(pools)
            if i==len(pools):out.append(1<<v)
            else:out[i]|=1<<v
            child=dfs(remaining^(1<<v),tuple(out));children.append([i,child])
        nodes.append({'remaining':hex(remaining),'pools':[hex(p) for p in pools],'variable':v,'children':children});return len(nodes)-1
    root=None;answer={}
    try:
        for a in range(n):
            for b in range(a):
                if not valid((1<<a)|(1<<b)):pairbad[a]|=1<<b;pairbad[b]|=1<<a
        root=dfs((1<<n)-1,());status='UNSAT'
    except Found as f:status='SAT';answer['pools']=[sorted(v for v in range(n) if p>>v&1) for p in f.pools];answer['prefix_phases']=[phases(rows,set(p)) for p in answer['pools']]
    except Limit as e:status='UNKNOWN';answer['limit']=str(e)
    return {'n':n,'cap':cap,'limits':limits,'status':status,'root':root,'nodes':nodes,'pair_bad':[hex(v) for v in pairbad],'states':states,'queries':queries,'new_predicates':new,'seconds':time.monotonic()-start,**answer}
