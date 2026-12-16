"""Literal set certificate checker, independent of search/producer/codec."""
def members(h,n):
    v=int(h,16);assert 0<=v<1<<n
    return frozenset(j for j in range(n) if v>>j&1)

def validate(r,times,n,cap,limits):
    assert r['times']==times and r['n']==n and r['cap']==cap and r['limits']==limits and 0<=r['tests']<=limits['tests'] and 0<=r['states']<=limits['states']
    patterns=[[frozenset((p+t)%n for t in T) for p in range(n)] for T in times];anchor=min(range(n),key=lambda c:(-len(times[c]),c));assert r['anchor']==anchor
    initial=(frozenset(set(range(n))-{anchor}),frozenset({0}),patterns[anchor][0]);nodes=r['nodes'];assert len(nodes)<=r['states'];states=[(members(v['R'],n),members(v['U'],n),members(v['S'],n)) for v in nodes]
    for i,node in enumerate(nodes):
        R,U,S=states[i];c=node['c'];assert c in R and anchor not in R and 0 in U and len(U)==n-len(R) and len(S)<=cap and patterns[anchor][0]<=S
        allowed={p:S|patterns[c][p] for p in range(n) if p not in U and len(S|patterns[c][p])<=cap};children=node['children'];assert len(children)==len(allowed) and {p for p,_ in children}==set(allowed)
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
