from clip_rest import *
F=Path(__file__)
def independent():
    # Bound D1 and D2 via D3, with D0 as reference.
    from itertools import product
    ans=set()
    for b,c,d,e in product(range(-4,5),range(-4,5),range(-2,3),range(-2,3)):
        if max(abs(d-b),abs(c-d),abs(e-c))>2:continue
        for a in range(83):
            D=[(a+x)%83 for x in (0,b,c,d,e)]
            # D_i is the sum of steps i,i+1,i+2. Derive each individual
            # step by adding two consecutive triples that wrap by one cell.
            net=sum(D)*pow(3,-1,83)%83
            moves=[(D[i]+D[(i+3)%5]-net)%83 for i in range(5)]
            assert all(sum((moves*2)[i:i+3])%83==D[i] for i in range(5))
            s=net*pow(5,-1,83)%83
            q=tuple((sum(moves[:i])-i*s)%83 for i in range(5))
            if not all(distance(D[i]+D[j]+net,net*6)<=4 for i in (0,4) for j in (2,4)):continue
            ans.add((s,q))
    return ans
def main():
    allcases=independent()
    assert allcases==set(schedules())
    print(len(allcases))
    # Confirm that every omitted schedule fails via an independently
    # searched component, using actual cumulative step differences.
    records={(s,tuple(q)) for s,q in json.loads(A.with_suffix('.json').read_bytes())}
    def possible(g,s,q):
        nodes=g[0]
        adj=defaultdict(list)
        for (a,i),(b,j),*_ in es:
            x,y=data[a][i],data[b][j]
            delta=((j-i)*s+q[j%5]-q[i%5])%83
            adj[x].append((y,delta));adj[y].append((x,-delta))
        def dfs(pos):
            if len(pos)==len(nodes):return True
            options={}
            for x in pos:
                for y,d in adj[x]:
                    if y not in pos:
                        options.setdefault(y,set(range(83))-set(pos.values())).intersection_update((pos[x]+d+r)%83 for r in (-1,0,1))
            y=min(options,key=lambda y:len(options[y]))
            return any(dfs(pos|{y:t}) for t in options[y])
        return dfs({nodes[-1]:0})
    for s,q in allcases-records:assert not all(possible(g,s,q) for g in gs)
    l,j,r=[{(s,tuple(q)):v for s,q,v,*_ in json.loads(x.with_suffix('.json').read_bytes())} for x in (B,J,R)]
    assert set(l)==records
    assert set(j)=={x for x in records if x[0]<=41 and l[x] and l[reverse(*x)]}
    assert set(r)=={x for x in j if j[x]}
    j.update(r)
    assert all(not l[x] or not l[reverse(*x)] or not j[x if x[0]<=41 else reverse(*x)] for x in records)
    print(len(records),len(j),len(r))
    # Also test the opposite orientation from scratch, skipping all earlier filters.
    jobs=[x for x in sorted(records) if x[0]>41]
    assert len(jobs)==1352
    with ThreadPoolExecutor(12) as pool:
        out=list(pool.map(lambda x:test(x,37,1000000000,7),jobs))
    F.with_suffix('.json').write_text(json.dumps(out))
    print(Counter(x[2] for x in out),sum(x[3] for x in out))
if __name__=='__main__':main()
