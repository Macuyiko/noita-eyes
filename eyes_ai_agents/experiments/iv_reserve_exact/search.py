import time
class Limit(Exception):pass
class Found(Exception):
    def __init__(self,q,S):self.q=q;self.S=S

def search(times,n,cap,limits):
    assert len(times)==n and all(T==sorted(set(T)) and all(0<=t<n for t in T) for T in times)
    patterns=[[sum(1<<((rank+t)%n) for t in T) for rank in range(n)] for T in times]
    order=sorted(range(n),key=lambda c:(-len(times[c]),c));anchor=order[0];assigned=[-1]*n;assigned[anchor]=0;nodes=[];memo={};tests=states=hits=0;started=time.perf_counter()
    def tick():
        nonlocal tests
        if tests>=limits['tests']:raise Limit('TEST_CAP')
        tests+=1
    def dfs(R,U,S):
        nonlocal states,hits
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
                tick()
                if U>>rank&1:continue
                union=S|patterns[c][rank];size=union.bit_count()
                if size<=cap:possible.append((size,rank,union))
            if not possible:
                nodes.append({'R':hex(R),'U':hex(U),'S':hex(S),'c':c,'children':[]});memo[key]=len(nodes)-1;return len(nodes)-1
            if best is None or len(possible)<len(best):best=possible;variable=c
        children=[]
        for _,rank,union in sorted(best):
            assigned[variable]=rank;child=dfs(R^(1<<variable),U|(1<<rank),union);children.append([rank,child])
        assigned[variable]=-1;nodes.append({'R':hex(R),'U':hex(U),'S':hex(S),'c':variable,'children':children});memo[key]=len(nodes)-1;return len(nodes)-1
    S=patterns[anchor][0];out={'anchor':anchor,'times':times,'n':n,'cap':cap,'limits':limits.copy(),'root':None}
    try:
        tick()
        if S.bit_count()>cap:out.update(status='UNSAT_ANCHOR')
        else:out.update(status='UNSAT',root=dfs(((1<<n)-1)^(1<<anchor),1,S))
    except Found as f:out.update(status='SAT',q=f.q,support=[j for j in range(n) if f.S>>j&1])
    except Limit as e:out.update(status='UNKNOWN',limit=str(e))
    out.update(nodes=nodes,tests=tests,states=states,memo_hits=hits,seconds=time.perf_counter()-started);return out
