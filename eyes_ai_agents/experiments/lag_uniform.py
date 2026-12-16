from lag_neighbor import *
f=Path(__file__)
def pairs(K,S,d):
    return [(h,(h+d*S)%83) for h in range(K)if (h+d*S)%83<K]
def controls():
    rng=random.Random(2234)
    for K in range(3,42):
        for rep in range(8):
            # Build a permutation with one 2-cycle and one 3-cycle, all heads separated.
            order=list(range(K));rng.shuffle(order)
            u,v=order[:2];P=list(range(83));blanks=list(range(K,83));rng.shuffle(blanks)
            for h in order:
                j=blanks.pop();P[h]=j;P[j]=h
            j=blanks.pop();P[P[u]]=j;P[j]=u
            tail=[i for i in range(83) if i not in (u,v,P[u],P[v],j) and P[i]>=K]
            dest=[P[i]for i in tail];rng.shuffle(dest)
            for i,z in zip(tail,dest):P[i]=z
            assert sorted(P)==list(range(83)) and min(P[:K])>=K
            p=rng.randrange(K)
            if p in (u,v) and K>2:p=order[2]
            deck=list(range(83));rng.shuffle(deck)
            def fork(h):
                a=p;d=deck[:];states=[]
                for b in [h]+[rng.randrange(K)for _ in range(3)]:
                    states.append(d[:])
                    d[a],d[b]=d[b],d[a]
                    nxt=[None]*83
                    for i,c in enumerate(d):nxt[P[i]]=c
                    d=nxt;a=b
                return states
            w,e=fork(u),fork(v)
            assert w[3][u]==e[2][v]==deck[p]
            assert e[3][u]==deck[u] and w[2][v]==deck[v]
            assert w[1][:K]==e[1][:K]
    return 312
def run():
    rows={k:v[1:]for k,v in D.items()}
    enabled={k:[s for s in range(k,42) if pairs(k,s,2)and pairs(k,s,3)] for k in range(1,42)}
    assert min(k for k in enabled if enabled[k])==18
    w,e=D['W1'],D['E2']
    assert w[1:25]==e[1:25] and w[25]!=e[25] and e[27]==w[28]==52 and 52 not in (e[25],w[25])
    hits={d:[(k,i-1,i+d)for k,r in D.items()for i in range(2,len(r)-d)if r[i]==r[i+d]] for d in [2,3]}
    tests={}
    for S in range(37,42):
        d,r=plant(rows,S,37,S)
        dom=screen(r,S)
        assert dom and all(c in dom[x]for x,c in enumerate(d))
        dom=screen(rows,S)
        tests[S]=dict(remaining=sum(map(len,dom)),lag2=pairs(37,S,2),lag3=pairs(37,S,3))
    print(enabled[37], {d:len(h)for d,h in hits.items()})
    print({s:v['remaining']for s,v in tests.items()})
    result=dict(coordinates='raw zero-based header-inclusive [1,end)',enabled=enabled,head_pairs=hits,tests=tests,controls=controls(),
        hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in [f,C,f.with_name('lag_neighbor.py'),f.with_name('branch_phase.py'),f.with_name('branch_min.py')]})
    f.with_suffix('.json').write_text(json.dumps(result,indent=1))
if __name__=='__main__':run()

