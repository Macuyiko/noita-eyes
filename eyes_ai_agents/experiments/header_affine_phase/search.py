import time
class Limit(Exception):pass
class Found(Exception):
    def __init__(self,q,S):self.q=q;self.S=S

def search(rows,n,cap,limits,offsets):
    assert len(offsets)==len(rows)
    times=[{(t+offsets[m])%n for m,row in enumerate(rows) for t,c in enumerate(row) if c==v} for v in range(n)]
    patterns=[[sum(1<<((rank-t)%n) for t in ts) for rank in range(n)] for ts in times]
    order=sorted(range(n),key=lambda c:(-len(times[c]),c));anchor=order[0];assigned=[-1]*n;assigned[anchor]=0;nodes=[];memo={};tests=0;states=0;hits=0;started=time.perf_counter()
    def dfs(R,U,S):
        nonlocal tests,states,hits
        key=(R,U,S)
        if key in memo:hits+=1;return memo[key]
        if states>=limits['states']:raise Limit('STATE_CAP')
        if time.perf_counter()-started>limits['seconds']:raise Limit('TIME_SAFETY')
        states+=1
        if not R:raise Found(assigned[:],S)
        best=None;variable=None
        for c in [c for c in order if R>>c&1][:4]:
            possible=[]
            for rank in range(n):
                if U>>rank&1:continue
                if tests>=limits['tests']:raise Limit('TEST_CAP')
                tests+=1;union=S|patterns[c][rank];size=union.bit_count()
                if size<=cap:possible.append((size,rank,union))
            if not possible:
                record={'remaining':hex(R),'used':hex(U),'support':hex(S),'variable':c,'kind':'empty','children':[]};nodes.append(record);memo[key]=len(nodes)-1;return len(nodes)-1
            if best is None or len(possible)<len(best):best=possible;variable=c
        children=[]
        for _,rank,union in sorted(best):
            assigned[variable]=rank;child=dfs(R^(1<<variable),U|(1<<rank),union);children.append([rank,child])
        assigned[variable]=-1;nodes.append({'remaining':hex(R),'used':hex(U),'support':hex(S),'variable':variable,'kind':'branch','children':children});memo[key]=len(nodes)-1;return len(nodes)-1
    R=((1<<n)-1)^(1<<anchor);S=patterns[anchor][0];result={'anchor':anchor,'times':[sorted(v) for v in times],'patterns':[[hex(v) for v in row] for row in patterns]}
    try:
        if S.bit_count()>cap:
            result.update(status='UNSAT_ANCHOR',root=None)
        else:result.update(status='UNSAT',root=dfs(R,1,S))
    except Found as f:
        offset=f.q[0];Q=[(v-offset)%n for v in f.q];support=sorted((v-offset)%n for v in range(n) if f.S>>v&1);result.update(status='SAT',q=Q,S=support,root=None)
    except Limit as e:result.update(status='UNKNOWN',limit=str(e),root=None)
    result.update(nodes=nodes,tests=tests,states=states,memo_hits=hits,seconds=time.perf_counter()-started,limits=limits.copy(),n=n,cap=cap)
    return result
