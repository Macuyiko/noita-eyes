from column_orbit import *
V=Path(__file__);J=V.with_name('packet_zero.json')
data=json.loads(J.read_bytes())
def solve(p,ties):
    assert sorted(p)==list(range(83))
    loc={};occ={c:[] for c in p};R={c:set(p) for c in p}
    for k,end in data['ends'].items():
        deck=list(range(83))
        for t,c in enumerate(D[k][:end]):
            z=[deck.index(i) for i in range(83)]
            loc[k,t]=z;occ[c].append(z)
            if t in data['triggers'][k]:
                R[c]&={deck[0]}
                deck=[deck[p.index(i)] for i in range(83)]
            else:
                R[c].discard(deck[0])
                deck=deck[1:]+deck[:1]
    forbidden=1<<p[0]
    def guard(H):return H.bit_count()<=37 and not (forbidden&H or H&(H>>1))
    M={c:[(r,sum(1<<j for j in {z[r] for z in occ[c]})) for r in R[c]] for c in p if occ[c]}
    first=None;common=(1<<len(fixed))-1;possible=0;count=0;nodes=0;best=0
    def dfs(A,used,H,remaining):
        nonlocal first,count,common,possible,nodes,best
        nodes+=1
        if nodes>100000:raise TimeoutError
        if not remaining:
            count+=1
            bits=sum(1<<i for i,(u,v,d) in enumerate(fixed) if loc[u][A[get(u)]]==loc[v][A[get(v)]])
            assert all(bits>>i&1 for i in ties)
            possible|=bits;common&=bits
            if first is None or bits.bit_count()>best:
                best=bits.bit_count()
                deck=[-1]*83
                for c,r in A.items():deck[r]=c
                rest=iter(sorted(set(p)-set(A)))
                deck=[next(rest) if x<0 else x for x in deck]
                heads=[i for i in range(83) if H>>i&1]
                first=[deck,p,heads]
            return
        nxt={};pick=-1;mn=84
        for c,domain in remaining.items():
            ds=[(r,h) for r,h in domain if r not in used and guard(H|h)]
            if not ds:return
            if len(ds)<mn:mn=len(ds);pick=c
            nxt[c]=ds
        for i in ties:
            u,v,_=fixed[i]
            for a,b in [(u,v),(v,u)]:
                c,d=get(a),get(b)
                if c in A:continue
                ok={loc[b][A[d]]} if d in A else {loc[b][j] for j,h in nxt[d]}
                nxt[c]=[(j,h) for j,h in nxt[c] if loc[a][j] in ok]
                if not nxt[c]:return
                if len(nxt[c])<mn:mn=len(nxt[c]);pick=c
        for r,h in nxt.pop(pick):
            A[pick]=r
            dfs(A,used|{r},H|h,nxt)
            del A[pick]
            if first:return
    capped=False
    try:dfs({},set(),1,M)
    except TimeoutError:capped=True

    if first:
        for k,end in data['ends'].items():
            deck=first[0].copy()
            for t,c in enumerate(D[k][:end]):
                a=deck.index(c)
                assert a in first[2] and (a==0)==(t in data['triggers'][k])
                deck=[deck[p.index(i)] for i in range(83)] if not a else deck[1:]+deck[:1]
    return dict(count=count,capped=capped,nodes=nodes,possible=possible,common=common,key=first,sha=sha(json.dumps(first).encode()),best=best)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    ps=sorted(set(tuple(x[1:]) for x in data['survivors']))
    results=[]
    with ProcessPoolExecutor(8) as ex:
        for i in [4,0,14,35,25,41]:
            res=list(ex.map(solve,ps,[[i]]*len(ps),chunksize=6))
            idx=[j for j,x in enumerate(res) if x['key'] or x['capped']]
            print(i,fixed[i],len(idx),sum(x['capped'] for x in res),flush=True)
            results.append(dict(i=i,idx=idx,res=res))
            if any(not set(idx)&set(old['idx']) for old in results):break
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (J,V,C,V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='same raw zero-based positions as packet_zero.json',fixed=fixed,cap=100000,results=results))+'\n')
