from fresh_slots import *
T=Path(__file__)
lib=ct.CDLL(str(Path(tempfile.gettempdir())/'freshpositions.dll'))
def solve(h):
    data=json.loads(C.read_bytes())['full']
    weak=policies(data)[1];dom=admissible(data,h)
    gs=groups(data,h,weak)
    k=44-h
    out=(ct.c_uint64*84)()
    v=lib.one(pack(gs,83),k,len(gs),60000000,out)
    assert v==1
    pos={x:(p[0]+out[i+1])%83 for i,(g,s) in enumerate(gs) for x,p in g.items()}
    assert sorted(pos.values())==list(range(83))
    inp={(a,i):(pos[c]-i)%83 for a,r in data.items() for i,c in enumerate(r) if i>=h and r.index(c,h)==i}
    slots=set(inp.values());assert len(slots)==k
    for g in components(weak):
        assert len({inp[u] for u in g if u in inp})<=1
    candidates={u:{(pos[x]-u[1])%83 for x in d}&slots for u,d in dom.items()}
    bad=[[u for u in g] for g in components(weak) if not set.intersection(*(candidates[u] for u in g))]
    holes=[u for u,x in candidates.items() if not x]
    root=sorted(pos,key=pos.get)
    print(h,k,out[0],len(bad),len(holes),flush=True)
    return dict(h=h,k=k,nodes=out[0],root=root,slots=sorted(slots),holes=holes,contradictions=bad,hash=hashlib.sha256(bytes(root+sorted(slots))).hexdigest())
if __name__=='__main__':
    with ThreadPoolExecutor(2) as pool:out=list(pool.map(solve,[0,1]))
    T.with_suffix('.json').write_text(json.dumps(out))
