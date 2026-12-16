from fresh_two import *
Z=Path(__file__)
lib=ct.CDLL(str(Path(tempfile.gettempdir())/'freshcover.dll'))
def rules(gs,data,h,edges,q):
    ranks={x:(j,f[0]) for j,(g,s) in enumerate(gs) for x,f in g.items()}
    offsets=(0,*q)
    dom=admissible(data,h)
    out=bytearray()
    for x,(i,p) in ranks.items():
        for y,(j,r) in ranks.items():
            if x<y:out.extend((i,j,(p-r)%83))
    for group in components(edges):
        for u in group:
            if len(dom[u])!=1:continue
            i,p=ranks[next(iter(dom[u]))]
            for v in group:
                if v==u:continue
                d=v[1]+offsets[v[1]%5]-u[1]-offsets[u[1]%5]
                for y,(j,r) in ranks.items():
                    if y not in dom[v]:out.extend((i,j,(p+d-r)%83))
    return bytes(out)
def run(gs,data,h,edges,q,k,limit):
    g=profile(gs,q)
    z=rules(g,data,h,edges,q)
    out=(ct.c_uint64*84)()
    v=lib.scan(pack(g,83),k,len(g),limit,out,z,len(z)//3)
    ans=dict(q=q,status=v,nodes=out[0])
    if v==1:
        rank={x:(f[0]+out[i+1])%83 for i,(p,s) in enumerate(g) for x,f in p.items()}
        assert sorted(rank.values())==list(range(83))
        dom=admissible(data,h);off=(0,*q)
        slots={u:(rank[next(iter(v))]-u[1]-off[u[1]%5])%83 for u,v in dom.items() if len(v)==1}
        H=set(slots.values());assert len(H)<=k
        live={u:{(rank[x]-u[1]-off[u[1]%5])%83 for x in v}&H for u,v in dom.items()}
        for group in components(edges):
            if any(u in slots for u in group):assert set.intersection(*(live[u] for u in group))
        ans.update(root=sorted(rank,key=rank.get),H=sorted(H),holes=[u for u in live if not live[u]],fail=[g for g in components(edges) if not set.intersection(*(live[u] for u in g))])
    return ans
def main():
    data=json.loads(C.read_bytes())['full']
    src=T.with_name('fresh_hall.json')
    results=[]
    for obj in json.loads(src.read_bytes()):
        h=obj['h'];edges=policies(data)[1];gs=groups(data,h,edges)
        def one(q):return run(gs,data,h,edges,q,37,10000000)
        with ThreadPoolExecutor(10) as pool:
            z=list(pool.map(one,[r['q'] for r in obj['results'] if r['status']==-1]))
        print(h,Counter(x['status'] for x in z),sum(x['nodes'] for x in z),flush=True)
        results.append(dict(h=h,results=z))
        Z.with_suffix('.json').write_text(json.dumps(results))
if __name__=='__main__':main()


