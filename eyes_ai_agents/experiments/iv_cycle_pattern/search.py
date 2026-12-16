import time

class Limit(Exception):pass
class Found(Exception):
    def __init__(self,q,A):self.q=q;self.A=A

def structure(lengths):
    starts=[];owner=[];b=0
    for c,L in enumerate(lengths):starts.append(b);owner.extend([c]*L);b+=L
    return starts,owner

def patterns(lengths,times):
    starts,owner=structure(lengths);m=sum(lengths);out=[]
    for T in times:
        row=[]
        for p in range(m):
            c=owner[p];b=starts[c];L=lengths[c]
            row.append(sum(1<<y for y in {b+(p-b+t)%L for t in T}))
        out.append(row)
    return out

def context(q,starts,owner):
    m=len(q);first=[-1]*len(starts);mins=[m]*len(starts)
    for x,p in enumerate(q):
        if p>=0:
            c=owner[p];mins[c]=min(mins[c],x)
            if p==starts[c]:first[c]=x
    return first,mins

def allowed(x,p,R,starts,owner,lengths,first,mins):
    c=owner[p]
    if p==starts[c]:
        if x>=mins[c]:return False
        for j,L in enumerate(lengths):
            if L==lengths[c] and first[j]>=0:
                if (j<c and first[j]>=x) or (j>c and first[j]<=x):return False
    elif first[c]>=0:
        if first[c]>=x:return False
    else:
        if not ((R^(1<<x))&((1<<min(mins[c],x))-1)):return False
    return True

def partial_ok(q,R,starts,owner,lengths):
    first,mins=context(q,starts,owner)
    for c,a in enumerate(first):
        if a>=0:
            if a!=mins[c]:return False
        elif not (R&((1<<mins[c])-1)):return False
    for c,L in enumerate(lengths):
        for d in range(c+1,len(lengths)):
            if lengths[d]==L and first[c]>=0 and first[d]>=0 and first[c]>=first[d]:return False
    return True

def solve_root(lengths,times,cap,anchor,limits,notify=lambda **k:None):
    m=len(times);B=patterns(lengths,times);starts,owner=structure(lengths)
    q=[-1]*m;q[0]=anchor;tests=states=0;begun=time.perf_counter();maxdepth=1
    def tick():
        nonlocal tests
        if tests>=limits['tests']:raise Limit('TEST_CAP')
        tests+=1
    def dfs(R,U,A):
        nonlocal states,maxdepth
        if states>=limits['states']:raise Limit('STATE_CAP')
        if time.perf_counter()-begun>=limits['seconds']:raise Limit('TIME_SAFETY')
        states+=1;maxdepth=max(maxdepth,m-R.bit_count())
        if states%1000==0:notify(tests=tests,states=states,maxdepth=maxdepth)
        if not partial_ok(q,R,starts,owner,lengths):return
        if not R:raise Found(q[:],A)
        first,mins=context(q,starts,owner);best=None;variable=None
        for x in [x for x in range(m) if R>>x&1][:4]:
            choices=[]
            for p in range(m):
                tick()
                if U>>p&1 or not allowed(x,p,R,starts,owner,lengths,first,mins):continue
                union=A|B[x][p]
                if union.bit_count()<=cap:choices.append((union.bit_count(),p,union))
            if not choices:return
            if best is None or len(choices)<len(best):best=choices;variable=x
        for size,p,union in sorted(best):
            q[variable]=p;dfs(R^(1<<variable),U|(1<<p),union);q[variable]=-1
    result=dict(anchor=anchor,limits=limits.copy())
    try:
        tick();A=B[0][anchor]
        if A.bit_count()<=cap:dfs(((1<<m)-1)^1,1<<anchor,A)
        result.update(status='UNSAT_UNVERIFIED')
    except Found as f:result.update(status='SAT',q=f.q,S=[p for p in range(m) if f.A>>p&1])
    except Limit as e:result.update(status='UNKNOWN',limit=str(e))
    result.update(tests=tests,states=states,maxdepth=maxdepth,seconds=time.perf_counter()-begun)
    return result

def solve(job,notify=lambda **k:None):
    lengths=job['lengths'];m=job['m'];assert sum(lengths)==m and lengths==sorted(lengths) and len(job['times'])==m
    assert all(T==sorted(set(T)) and all(t>=0 for t in T) for T in job['times'])
    starts,owner=structure(lengths);roots=[];last=None
    for c,L in enumerate(lengths):
        if L!=last:roots.append(starts[c])
        last=L
    k=len(roots);budget=job['budget'];limits=dict(tests=budget['tests']//k,states=budget['states']//k,seconds=budget['seconds']/k)
    out=dict(status='UNSAT_UNVERIFIED',roots=[],root_slots=roots,root_limits=limits)
    for i,p in enumerate(roots):
        notify(event='ROOT_ENTER',root=i,anchor=p,limits=limits)
        r=solve_root(lengths,job['times'],job['cap'],p,limits,lambda **kw:notify(event='PROGRESS',root=i,**kw));out['roots'].append(r)
        notify(event='ROOT_RETURN',root=i,status=r['status'],tests=r['tests'],states=r['states'],maxdepth=r['maxdepth'])
        if r['status']=='SAT':out.update(status='SAT',q=r['q'],S=r['S']);break
    if out['status']!='SAT' and any(r['status']=='UNKNOWN' for r in out['roots']):out['status']='UNKNOWN_BUDGET'
    return out
