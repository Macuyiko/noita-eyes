"""Literal set certificate checker, independent of search/producer/codec."""
def members(h,n):
    v=int(h,16);assert 0<=v<1<<n
    return frozenset(j for j in range(n) if v>>j&1)

def capacity_oracle(richness,U,S,n,cap):
    # All capacities and all exact-size even/odd allocations, no forced-count formula.
    import itertools
    half=n//2;e=sum(j%2==0 for j in U);o=len(U)-e;E=sum(j%2==0 for j in S);O=len(S)-E
    if e>half or o>half:return False
    for A in range(half+1):
        for B in range(half+1):
            if A+B>cap or A<E or B<O:continue
            for even_tokens in itertools.combinations(range(len(richness)),half-e):
                even_tokens=set(even_tokens)
                if all(r<=(A if x in even_tokens else B) for x,r in enumerate(richness)):return True
    return False

def capacity_check(richness,R,U,S,n,cap):
    # Independent literal eligibility intervals / two-bin Hall criterion.
    half=n//2;slots=[half-sum(j%2==p for j in U) for p in (0,1)];required=[sum(j%2==p for j in S) for p in (0,1)];rr=[richness[x] for x in sorted(R)]
    for A in range(required[0],min(half,cap-required[1])+1):
        for B in range(required[1],min(half,cap-A)+1):
            eligible=[{p for p,bound in enumerate((A,B)) if v<=bound} for v in rr]
            if all(eligible) and all(sum(e=={p} for e in eligible)<=slots[p] for p in (0,1)):return True
    return False

def validate(r,times,n,cap,limits,parity=False):
    assert r['times']==times and r['n']==n and r['cap']==cap and r['limits']==limits and 0<=r['tests']<=limits['tests'] and 0<=r['states']<=limits['states']
    assert r['parity']==parity and (not parity or (n%2==0 and all(t%2==0 for T in times for t in T)))
    patterns=[[frozenset((p+t)%n for t in T) for p in range(n)] for T in times];anchor=min(range(n),key=lambda c:(-len(times[c]),c));assert r['anchor']==anchor
    initial=(frozenset(set(range(n))-{anchor}),frozenset({0}),patterns[anchor][0]);nodes=r['nodes'];assert len(nodes)<=r['states'];states=[(members(v['R'],n),members(v['U'],n),members(v['S'],n)) for v in nodes];capacity_cache={}
    def check_capacity(R,U,S):
        key=(R,sum(j%2==0 for j in U),sum(j%2==1 for j in U),sum(j%2==0 for j in S),sum(j%2==1 for j in S))
        if key not in capacity_cache:capacity_cache[key]=capacity_check(list(map(len,times)),R,U,S,n,cap)
        return capacity_cache[key]
    for i,node in enumerate(nodes):
        R,U,S=states[i];c=node['c'];assert anchor not in R and 0 in U and len(U)==n-len(R) and len(S)<=cap and patterns[anchor][0]<=S
        if node.get('kind')=='capacity':
            assert parity and c is None and not node['children'] and not capacity_check(list(map(len,times)),R,U,S,n,cap);continue
        assert c in R
        allowed={p:S|patterns[c][p] for p in range(n) if p not in U and len(S|patterns[c][p])<=cap and (not parity or check_capacity(R-{c},U|{p},S|patterns[c][p]))};children=node['children'];assert len(children)==len(allowed) and {p for p,_ in children}==set(allowed)
        for p,child in children:assert isinstance(child,int) and 0<=child<i and states[child]==(R-{c},U|{p},allowed[p])
    if r['status']=='UNSAT_ANCHOR':assert len(initial[2])>cap and not nodes and r['root'] is None
    elif r['status']=='UNSAT':
        root=r['root'];assert isinstance(root,int) and 0<=root<len(nodes) and states[root]==initial
        reached=set();stack=[root]
        while stack:
            j=stack.pop()
            if j not in reached:reached.add(j);stack.extend(v for _,v in nodes[j]['children'])
        assert len(reached)==len(nodes)
    elif r['status']=='SAT':
        q=r['q'];support=r['support'];assert sorted(q)==list(range(n)) and q[anchor]==0 and support==sorted(set(support)) and len(support)<=cap and set(support)=={(q[x]+t)%n for x,T in enumerate(times) for t in T} and r['root'] is None
    else:
        assert r['status']=='UNKNOWN' and r['root'] is None
        if r['limit']=='TEST_CAP':assert r['tests']==limits['tests']
        elif r['limit']=='STATE_CAP':assert r['states']==limits['states']
        else:assert r['limit']=='TIME_SAFETY' and r['seconds']>=limits['seconds']
    return len(nodes)
