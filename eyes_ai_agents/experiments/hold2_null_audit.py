from hold2_null import *
from functools import lru_cache
src=Path(__file__)
def feasible(tok,n):
    # All displacements within components are multiples of shift difference.
    # Preserve equalities for unedited cells, allow extra choices on edits.
    @lru_cache(None)
    def join(edges,x,y,d):
        if x==y:return edges if not d else None
        g=defaultdict(list)
        for u,v,e in edges:g[u].append((v,e));g[v].append((u,-e))
        Q=[x];pos={x:0}
        for u in Q:
            for v,e in g[u]:
                if v not in pos:pos[v]=(pos[u]+e)%n;Q.append(v)
        if y in pos:return edges if pos[y]==d else None
        Q=[y];pos[y]=d
        for u in Q:
            for v,e in g[u]:
                if v not in pos:pos[v]=(pos[u]+e)%n;Q.append(v)
        if len(set(pos.values()))!=len(pos):return None
        return edges+((x,y,d),)
    @lru_cache(None)
    def visit(j,i,d,budget,edges):
        if budget<0:return False
        a,b,l,r=windows[j]
        if i==r:return j==1 or visit(1,21,0,8,edges)
        x,y=tok[a,i],tok[b,i]
        if (x==y)==(d==0):
            q=join(edges,x,y,d)
            if q is not None and visit(j,i+1,d,budget,q):return True
            if x==y:return False # same physical position and phase forces equality
        return budget>0 and any(visit(j,i+1,(d+s)%n,budget-1,edges)for s in (0,-1,1))
    result=visit(0,25,0,4,())
    visit.cache_clear();join.cache_clear()
    return result
def audit(r):
    rows=generate(r['m'],r['seed']) if r['m'] else real
    assert digest(json.dumps(rows).encode())==r['sha']
    tok=trace(rows)
    if r['status']=='fit':
        w=r['w'];shifts={int(x):v for x,v in w['shifts'].items()}
        assert len(shifts)<=37 and len(set(shifts.values()))==2
        # Independently decrypt using inverse card locations
        for a,b,l,t in windows:
            for k in (a,b):
                loc={x:i for i,x in enumerate(w['deck'])}
                assert set(loc)==set(range(83))
                hidden=w['deck'][82];p=0;tape=[]
                for x in rows[k][1:t]:
                    i=loc[x];assert i!=82
                    v=(i-p)%82;tape.append(v);p=(p+shifts[v])%82
                    loc[hidden]=i;loc[x]=82;hidden=x
                assert tape==w['tapes'][k]
            assert sum(x!=y for x,y in zip(w['tapes'][a],w['tapes'][b]))<= (4 if a=='E1' else 8)
        a,b=w['rot']
        assert feasible(tok,82//math.gcd(b-a,82))
        return 'fit'
    possible=any(feasible(tok,n) for n in (82,41,2))
    if r['status']=='excluded':assert not possible
    return 'unknown' if possible else 'excluded'
if __name__=='__main__':
    data=src.with_name('hold2_null.jsonl')
    rr=list(map(json.loads,data.read_text().splitlines()))
    with ProcessPoolExecutor(max_workers=6)as ex:result=list(ex.map(audit,rr,chunksize=8))
    for m in (0,1,2):
        print(m,Counter(s for s,r in zip(result,rr)if r['m']==m))
    src.with_suffix('.json').write_text(json.dumps(dict(status=result,hashes={v.name:digest(v.read_bytes()) for v in (C,data,src,src.with_name('hold2_null.json'))})))
