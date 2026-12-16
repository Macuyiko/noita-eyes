"""Independent direct-product action on12points and cosets as permutation sets."""
import collections,hashlib,itertools,json,math
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];I=tuple(range(12))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def embed(g):
    z,p=g;return tuple(3*p[x]+(t+z)%3 for x in range(4)for t in range(3))
def compose(a,b):return tuple(a[b[i]]for i in range(len(a)))
def inverse(a):return tuple(a.index(i)for i in range(len(a)))
def order(p):
    unseen=set(range(len(p)));lengths=[]
    while unseen:
        x=min(unseen);start=x;length=0
        while x in unseen:unseen.remove(x);x=p[x];length+=1
        assert x==start;lengths.append(length)
    return math.lcm(*lengths)
def generate(gens):
    reached={I};pending={I}
    while pending:
        x=pending.pop()
        for g in gens:
            y=compose(g,x)
            if y not in reached:reached.add(y);pending.add(y)
    return reached
def maps(rows,trim=0):
    out=[]
    for a,s,e,b,t in [('E4',68,102,'W4',71),('W1',29,57,'E2',34)]:
        m={}
        for i in range(trim,e-s):
            x,y=rows[a][s+i],rows[b][t+i];assert m.get(x,y)==y;m[x]=y
        assert len(m)==len(set(m.values()));out.append(m)
    return out
def component(ms):
    edges=collections.defaultdict(set)
    for m in ms:
        for x,y in m.items():edges[x].add(y);edges[y].add(x)
    seen={77};pending={77}
    while pending:
        x=pending.pop();new=edges[x]-seen;seen|=new;pending|=new
    return sorted(seen)
def action_builder(points,G):
    H=frozenset(embed(g)for g in points[0]);assert len(H)==3 and I in H and generate(H)==H
    cosets=[frozenset(embed(g)for g in point)for point in points]
    assert len(set(cosets))==24 and set().union(*cosets)==set(G)
    for coset in cosets:
        g=next(iter(coset));assert frozenset(compose(g,h)for h in H)==coset
    index={coset:i for i,coset in enumerate(cosets)}
    return lambda g:[index[frozenset(compose(g,h)for h in c)]for c in cosets]
def check_records(ms,nodes,fit,A,G,action,choices):
    ops=[]
    for m in ms:ops.extend([m,{y:x for x,y in m.items()}])
    keys=set();hits=0;aa=action(A)
    for rec in fit['records']:
        b,r=rec['B'],rec['root_point'];keys.add((b,r));bb=action(G[b]);perms=[aa,[aa.index(i)for i in range(24)],bb,[bb.index(i)for i in range(24)]]
        q={int(k):v for k,v in rec['assigned'].items()};assert q[77]==r and len(set(q.values()))==len(q)
        seen={77};pending={77}
        while pending:
            x=pending.pop()
            for op,m in enumerate(ops):
                if x in m and m[x]in q and q[m[x]]==perms[op][q[x]]and m[x]not in seen:seen.add(m[x]);pending.add(m[x])
        assert seen==set(q)
        f=rec['failure']
        if f:
            x,y,op=f['x'],f['y'],f['op'];assert ops[op][x]==y;z=perms[op][q[x]]
            if f['kind']=='edge':assert q[y]==f['actual']and z==f['required']and q[y]!=z
            else:assert y not in q and q[f['other']]==z==f['point']
        else:
            assert set(q)==set(nodes)and all(q[y]==perms[op][q[x]]for op,m in enumerate(ops)for x,y in m.items()if x in q);hits+=1
    assert keys==set(itertools.product(choices,range(24)))and len(keys)==len(fit['records'])
    assert hits==len(fit['hits']);return hits
def main():
    result=json.loads((HERE/'result.json').read_bytes());inp=json.loads((HERE/'inputs.json').read_bytes())
    for p,h in result['hashes'].items():assert sha(ROOT/p)==h
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    actual=maps(rows);nodes=component(actual);assert nodes==inp['nodes']and len(nodes)==23
    assert actual==[{int(k):v for k,v in m.items()}for m in inp['maps']]
    trim=maps(rows,1);assert component(trim)==nodes
    assert all({x:y for x,y in m.items()if x in nodes}=={x:y for x,y in t.items()if x in nodes}for m,t in zip(actual,trim))
    for ms in (actual,trim):
        a,b=ms;assert b[a[77]]==77 and b[a[22]]==26 and b[a[26]]==40
        assert a[b[79]]==79 and a[b[13]]==31 and {13,31}<set(nodes)
        chain=[33]
        for _ in range(6):chain.append(a[chain[-1]])
        assert chain==[33,77,79,63,31,69,17]
        assert [20,b[20],b[b[20]],b[b[b[20]]]]==[20,19,49,31]
    G=[embed(g)for g in inp['group']];assert len(set(G))==72 and I in G
    assert all(compose(g,h)in G for g,h in itertools.product(G,repeat=2))
    histogram=collections.Counter(order(g)for g in G);assert histogram=={1:1,2:9,3:26,4:6,6:18,12:12}
    subgroups={frozenset((I,g,compose(g,g)))for g in G if order(g)==3};assert len(subgroups)==13
    orbits=[];unseen=set(subgroups)
    while unseen:
        H=next(iter(unseen));orbit={frozenset(compose(compose(g,h),inverse(g))for h in H)for g in G};unseen-=orbit;orbits.append(orbit)
    assert sorted(map(len,orbits))==[1,4,8]
    A=embed(inp['A']);assert order(A)==12
    normalized=set()
    for p in itertools.permutations(range(4)):
        for flip in (1,-1):
            relabel=tuple(3*p[x]+flip*t%3 for x in range(4)for t in range(3));ri=inverse(relabel)
            normalized.add(compose(compose(relabel,A),ri))
            for H in subgroups:
                transformed=frozenset(compose(compose(relabel,h),ri)for h in H)
                assert any(H in orbit and transformed in orbit for orbit in orbits)
    assert normalized=={g for g in G if order(g)==12}
    sources=[];rejected=0;details=[]
    for model,src,sf,af in zip(inp['models'],inp['sources'],result['sources'],result['actual']):
        action=action_builder(model['points'],G)
        expected=[i for i,B in enumerate(G)if order(B)>=4 and order(compose(A,B))==3
                  and any(x==y for x,y in enumerate(action(compose(A,B))))and len(generate([A,B]))==72]
        assert expected==model['choices']
        sm=[{int(k):v for k,v in m.items()}for m in src['maps']];q={int(k):v for k,v in src['chart'].items()}
        assert set(q)==set(nodes)and len(set(q.values()))==23 and component(sm)==nodes
        for m,g in zip(sm,src['generators']):
            p=action(embed(g));assert all(q[y]==p[q[x]]for x,y in m.items())
        sh=check_records(sm,nodes,sf,A,G,action,expected);ah=check_records(actual,nodes,af,A,G,action,expected)
        assert sh>0 and ah==0;sources.append(sh);rejected+=len(af['records']);details.append(dict(kind=model['kind'],B_choices=len(expected),roots=len(af['records'])))
    assert rejected==480
    out=dict(passed=True,source_hits=sources,actual_rejected_roots=rejected,cases=details,order12_elements=len(normalized),order3_subgroup_classes=[1,4,8],
             trimmed_same_core=True,hashes={p:sha(HERE/p)for p in ['PLAN.md','run.py','check.py','inputs.json','result.json']})
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
