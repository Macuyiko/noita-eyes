"""Independent3x3-matrix coset actions and raw path/collision certificates."""
import collections,hashlib,itertools,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
I=(1,0,0,0,1,0,0,0,1)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def matrix(a,b):return (a%3,2*(a//3)%3,b%3,a//3,a%3,b//3,0,0,1)
def times(a,b):return tuple(sum(a[3*r+t]*b[3*t+c]for t in range(3))%3 for r in range(3)for c in range(3))
ELEMENTS={(a,b):matrix(a,b)for a in range(1,9)for b in range(9)}
REVERSE={m:g for g,m in ELEMENTS.items()}
INVERSE={m:next(n for n in REVERSE if times(m,n)==I)for m in REVERSE}
def order(m):
    p=I
    for i in range(1,73):
        p=times(p,m)
        if p==I:return i
    raise AssertionError('not finite')
def subgroup(m):
    out={I};p=m
    while p not in out:out.add(p);p=times(p,m)
    return frozenset(out)
def raw_maps(rows,trim=0):
    maps=[]
    for a,s,e,b,t in [('E4',68,102,'W4',71),('W1',29,57,'E2',34)]:
        m={}
        for k in range(trim,e-s):
            x,y=rows[a][s+k],rows[b][t+k];assert m.get(x,y)==y;m[x]=y
        assert len(m)==len(set(m.values()));maps.append(m)
    return maps
def connected(maps,root):
    neighbors=collections.defaultdict(set)
    for m in maps:
        for x,y in m.items():neighbors[x].add(y);neighbors[y].add(x)
    reached={root};pending={root}
    while pending:
        x=pending.pop();new=neighbors[x]-reached;reached|=new;pending|=new
    return sorted(reached)
def cosets(points):
    H=[matrix(1,b)for b in (0,1,2)]
    sets=[frozenset(times(matrix(a,b),h)for h in H)for a,b in points]
    assert len(sets)==len(set(sets))==24 and len(set().union(*sets))==72
    index={s:i for i,s in enumerate(sets)}
    def action(g):return [index[frozenset(times(g,h)for h in c)]for c in sets]
    return action
def receipts(maps,nodes,records,points,action):
    ops=[]
    for m in maps:ops.extend([m,{v:k for k,v in m.items()}])
    keys=set();hits=0
    for rec in records:
        a=rec['a'];root=rec['root_point'];keys.add((a,root))
        ai=REVERSE[INVERSE[matrix(a,0)]][0]
        A=action(matrix(a,0));B=action(matrix(ai,1));perms=[A,[A.index(i)for i in range(24)],B,[B.index(i)for i in range(24)]]
        q={int(k):v for k,v in rec['assigned'].items()};assert q[77]==root and len(q)==len(set(q.values()))
        # Every assigned value has a matching constraint path from the fixed root,
        # so it is forced in any completion; no producer propagation is trusted.
        reachable={77};pending={77}
        while pending:
            x=pending.pop()
            for op,m in enumerate(ops):
                if x in m and m[x]in q and q[m[x]]==perms[op][q[x]]and m[x]not in reachable:
                    reachable.add(m[x]);pending.add(m[x])
        assert reachable==set(q)
        fail=rec['failure']
        if fail:
            x,y,op=fail['x'],fail['y'],fail['op'];assert ops[op][x]==y
            z=perms[op][q[x]]
            if fail['kind']=='edge':assert q[y]!=z and q[y]==fail['actual']and z==fail['required']
            else:assert y not in q and q[fail['other']]==z==fail['point']
        else:
            assert set(q)==set(nodes)
            assert all(q[y]==perms[op][q[x]]for op,m in enumerate(ops)for x,y in m.items()if x in q)
            hits+=1
    primitive={a for a in range(1,9)if order(matrix(a,0))==8}
    assert keys==set(itertools.product(primitive,range(24)))and len(records)==96
    return hits
def main():
    result=json.loads((HERE/'result.json').read_bytes());inp=json.loads((HERE/'inputs.json').read_bytes())
    for p,h in result['hashes'].items():assert sha(ROOT/p)==h
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    maps=raw_maps(rows);assert maps==[{int(k):v for k,v in m.items()}for m in inp['maps']]
    nodes=connected(maps,77);assert nodes==inp['nodes']and len(nodes)==23
    trimmed=raw_maps(rows,1);assert connected(trimmed,77)==nodes
    assert all({x:y for x,y in m.items()if x in nodes}=={x:y for x,y in t.items()if x in nodes}for m,t in zip(maps,trimmed))
    for current in (maps,trimmed):
        ops=[]
        for m in current:ops.extend([m,{v:k for k,v in m.items()}])
        ends=set()
        for p in result['pair_paths']:
            pair=(77,22)
            for op in p['word']:pair=tuple(ops[op][x]for x in pair)
            assert pair==tuple(p['end'])and pair[0]==77;ends.add(pair[1])
        assert ends=={22,26,40}
        A,B=current;Bi={v:k for k,v in B.items()};assert A[Bi[63]]==60 and Bi[A[63]]==49
        assert [33,77,79,63,31,69,17]==[33,A[33],A[A[33]],A[A[A[33]]],A[A[A[A[33]]]],A[A[A[A[A[33]]]]],A[A[A[A[A[A[33]]]]]]]
    # Integer group-order exclusions below72.
    possible={m:[(n,m//n)for n in range(23,m+1)if m%n==0 and m//n>=3]for m in (69,70,71)}
    assert possible=={69:[(23,3)],70:[],71:[]}
    assert [n for n in (1,3)if n%23==1]==[1]and[n for n in (1,23)if n%3==1]==[1]
    # Matrix group inventory and all order-three subgroup conjugacy.
    assert all(times(a,b)in REVERSE for a,b in itertools.product(REVERSE,repeat=2))
    orders=collections.Counter(order(g)for g in REVERSE);assert orders=={1:1,2:9,3:8,4:18,8:36}
    H3={subgroup(g)for g in REVERSE if order(g)==3};assert len(H3)==4
    H0=next(iter(H3));images={frozenset(times(times(r,h),INVERSE[r])for h in H0)for r in REVERSE};assert images==H3
    eligible={(A,B)for A,B in itertools.product(REVERSE,repeat=2)if order(A)==8 and order(times(A,B))==3}
    recorded={(matrix(*A),matrix(*B))for A,B,r in result['eligible_pairs']};assert eligible==recorded and len(eligible)==288
    normalized=set()
    for a in range(1,9):
        if order(matrix(a,0))!=8:continue
        ai=REVERSE[INVERSE[matrix(a,0)]][0]
        A,B=matrix(a,0),matrix(ai,1)
        for r in REVERSE:normalized.add((times(times(r,A),INVERSE[r]),times(times(r,B),INVERSE[r])))
    assert normalized==eligible
    action=cosets(inp['points'])
    assert receipts(maps,nodes,result['actual']['receipts'],inp['points'],action)==0
    sources=[]
    for src,fit in zip(inp['sources'],result['sources']):
        sm=[{int(k):v for k,v in m.items()}for m in src['maps']];chart={int(k):v for k,v in src['chart'].items()};assert len(chart)==23 and len(set(chart.values()))==23
        assert connected(sm,77)==nodes
        for m,g in zip(sm,src['generators']):
            p=action(matrix(*g));assert all(chart[y]==p[chart[x]]for x,y in m.items())
        hits=receipts(sm,nodes,fit['receipts'],inp['points'],action);assert hits==len(fit['hits'])and hits>0;sources.append(hits)
    out=dict(passed=True,conditional_state_lower_bound=72,conditional_post77_state_lower_bound=3,source_hits=sources,
             actual_chart_roots_rejected=96,trimmed_same_core_problem=True,group_orders=dict(orders),eligible_pairs=288,
             hashes={p:sha(HERE/p)for p in ['PLAN.md','run.py','check.py','inputs.json','result.json']})
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
