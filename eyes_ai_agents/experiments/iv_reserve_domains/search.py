import time
class Limit(Exception):pass
class Found(Exception):
    def __init__(self,q,S):self.q=q;self.S=S

def profile(rr,e,o,half):
    if e<0 or o<0 or e+o!=len(rr):return None
    r=sorted(rr,reverse=True)
    return (r[o] if o<len(r) else 0,r[e] if e<len(r) else 0,max(r,default=0))

def permitted(p,E,O,half,cap):
    if p is None:return False
    a=max(E,p[0]);b=max(O,p[1]);M=p[2]
    return max(a,b,M)<=half and min(max(a,M)+b,a+max(b,M))<=cap

def capacity(richness,R,U,S,n,cap):
    half=n//2;even=sum(1<<j for j in range(0,n,2));e=(U&even).bit_count();o=U.bit_count()-e;E=(S&even).bit_count();O=S.bit_count()-E
    return permitted(profile([r for x,r in enumerate(richness) if R>>x&1],half-e,half-o,half),E,O,half,cap)

def search(times,n,cap,limits,parity=False):
    assert len(times)==n and all(T==sorted(set(T)) and all(0<=t<n for t in T) for T in times)
    assert not parity or (n%2==0 and all(t%2==0 for T in times for t in T))
    patterns=[[sum(1<<((rank+t)%n) for t in T) for rank in range(n)] for T in times]
    order=sorted(range(n),key=lambda c:(-len(times[c]),c));anchor=order[0];assigned=[-1]*n;assigned[anchor]=0;nodes=[];memo={};tests=states=hits=0;capacity_calls=capacity_prunes=domain_capacity_checks=domain_capacity_prunes=0;started=time.perf_counter();even=sum(1<<j for j in range(0,n,2));richness=list(map(len,times))
    def tick():
        nonlocal tests
        if tests>=limits['tests']:raise Limit('TEST_CAP')
        tests+=1
    def dfs(R,U,S):
        nonlocal states,hits,capacity_calls,capacity_prunes,domain_capacity_checks,domain_capacity_prunes
        key=(R,U,S)
        if key in memo:hits+=1;return memo[key]
        if states>=limits['states']:raise Limit('STATE_CAP')
        if time.perf_counter()-started>limits['seconds']:raise Limit('TIME_SAFETY')
        states+=1
        if parity:
            capacity_calls+=1
            if not capacity(list(map(len,times)),R,U,S,n,cap):
                capacity_prunes+=1;nodes.append({'R':hex(R),'U':hex(U),'S':hex(S),'kind':'capacity','c':None,'children':[]});memo[key]=len(nodes)-1;return len(nodes)-1
        if not R:raise Found(assigned[:],S)
        best=None;variable=None
        for c in [c for c in order if R>>c&1][:4]:
            possible=[]
            if parity:
                rr=[richness[x] for x in range(n) if x!=c and R>>x&1];e=(U&even).bit_count();o=U.bit_count()-e;profiles=[profile(rr,n//2-e-1,n//2-o,n//2),profile(rr,n//2-e,n//2-o-1,n//2)]
            for rank in range(n):
                tick()
                if U>>rank&1:continue
                union=S|patterns[c][rank];size=union.bit_count()
                if size<=cap:
                    if parity:
                        domain_capacity_checks+=1;E=(union&even).bit_count();O=size-E
                        if not permitted(profiles[rank%2],E,O,n//2,cap):domain_capacity_prunes+=1;continue
                    possible.append((size,rank,union))
            if not possible:
                nodes.append({'R':hex(R),'U':hex(U),'S':hex(S),'c':c,'children':[]});memo[key]=len(nodes)-1;return len(nodes)-1
            if best is None or len(possible)<len(best):best=possible;variable=c
        children=[]
        for _,rank,union in sorted(best):
            assigned[variable]=rank;child=dfs(R^(1<<variable),U|(1<<rank),union);children.append([rank,child])
        assigned[variable]=-1;nodes.append({'R':hex(R),'U':hex(U),'S':hex(S),'c':variable,'children':children});memo[key]=len(nodes)-1;return len(nodes)-1
    S=patterns[anchor][0];out={'anchor':anchor,'times':times,'n':n,'cap':cap,'limits':limits.copy(),'parity':parity,'root':None}
    try:
        tick()
        if S.bit_count()>cap:out.update(status='UNSAT_ANCHOR')
        else:out.update(status='UNSAT',root=dfs(((1<<n)-1)^(1<<anchor),1,S))
    except Found as f:out.update(status='SAT',q=f.q,support=[j for j in range(n) if f.S>>j&1])
    except Limit as e:out.update(status='UNKNOWN',limit=str(e))
    out.update(nodes=nodes,tests=tests,states=states,memo_hits=hits,capacity_calls=capacity_calls,capacity_prunes=capacity_prunes,domain_capacity_checks=domain_capacity_checks,domain_capacity_prunes=domain_capacity_prunes,seconds=time.perf_counter()-started);return out
