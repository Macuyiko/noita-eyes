import collections,hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PERMS=list(itertools.permutations(range(4)));IDENTITY=(0,(0,1,2,3));G=list(itertools.product(range(3),PERMS))
A=(1,(1,2,3,0));CYCLE=(1,2,0,3)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def product(a,b):return ((a[0]+b[0])%3,tuple(a[1][b[1][i]]for i in range(4)))
def inverse(a):return (-a[0]%3,tuple(a[1].index(i)for i in range(4)))
def order(g):
    x=IDENTITY
    for n in range(1,73):
        x=product(x,g)
        if x==IDENTITY:return n
    raise AssertionError('not group')
def generated(gens):
    seen={IDENTITY};todo=[IDENTITY]
    for g in todo:
        for h in gens:
            x=product(g,h)
            if x not in seen:seen.add(x);todo.append(x)
    return seen
def cosets(kind):
    h=(kind,CYCLE);H=generated([h]);assert len(H)==3
    unseen=set(G);points=[];lookup={}
    for g in G:
        if g not in unseen:continue
        coset=frozenset(product(g,x)for x in H);i=len(points);points.append(sorted(coset))
        for x in coset:lookup[x]=i
        unseen-=coset
    assert len(points)==24
    return points,lambda g:[lookup[product(g,tuple_point[0])]for tuple_point in points]
def raw(rows):
    maps=[]
    for a,s,e,b,t in [('E4',68,102,'W4',71),('W1',29,57,'E2',34)]:
        pairs=list(zip(rows[a][s:e],rows[b][t:t+e-s]));m=dict(pairs);assert len(m)==len(set(m.values()))and all(m[x]==y for x,y in pairs);maps.append(m)
    return maps
def component(maps,root):
    adj=collections.defaultdict(set)
    for m in maps:
        for x,y in m.items():adj[x].add(y);adj[y].add(x)
    seen={root};todo=[root]
    for x in todo:
        for y in sorted(adj[x]-seen):seen.add(y);todo.append(y)
    return sorted(seen)
def candidates(action):
    return [i for i,B in enumerate(G)if order(B)>=4 and order(product(A,B))==3
            and any(x==y for x,y in enumerate(action(product(A,B))))and len(generated([A,B]))==72]
def fit(maps,nodes,action,choices):
    ops=[]
    for m in maps:ops.extend([m,{y:x for x,y in m.items()}])
    records=[];hits=[]
    AA=action(A)
    for bi in choices:
        BB=action(G[bi]);perms=[AA,[AA.index(i)for i in range(24)],BB,[BB.index(i)for i in range(24)]]
        for r in range(24):
            q={77:r};used={r:77};todo=[77];failure=None
            for x in todo:
                for op,m in enumerate(ops):
                    if x not in m:continue
                    y=m[x];z=perms[op][q[x]]
                    if y in q:
                        if q[y]!=z:failure=dict(kind='edge',x=x,y=y,op=op,actual=q[y],required=z);break
                    elif z in used:failure=dict(kind='collision',x=x,y=y,op=op,other=used[z],point=z);break
                    else:q[y]=z;used[z]=y;todo.append(y)
                if failure:break
            rec=dict(B=bi,root_point=r,assigned=q,failure=failure);records.append(rec)
            if failure is None:assert set(q)==set(nodes);hits.append(rec)
    return dict(records=records,hits=hits)
def source(nodes,kind,seed,missing):
    points,action=cosets(kind);choices=candidates(action);assert choices
    rng=random.Random(seed);conj=rng.choice(G);ri=inverse(conj);gens=[product(product(conj,g),ri)for g in (A,G[choices[0]])]
    chart=dict(zip(nodes,rng.sample([i for i in range(24)if i!=missing],23)));inverse_chart={v:k for k,v in chart.items()};maps=[]
    for g in gens:
        p=action(g);maps.append({x:inverse_chart[p[v]]for x,v in chart.items()if p[v]in inverse_chart})
    assert component(maps,77)==nodes
    return dict(kind=kind,seed=seed,missing=missing,generators=gens,chart=chart,maps=maps)
def main():
    start=time.monotonic();rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    maps=raw(rows);nodes=component(maps,77);assert len(nodes)==23
    sources=[source(nodes,0,803000,0),source(nodes,1,803001,23)];source_fits=[];actual=[];models=[]
    for kind in (0,1):
        points,action=cosets(kind);choices=candidates(action);models.append(dict(kind=kind,points=points,choices=choices))
        sf=fit(sources[kind]['maps'],nodes,action,choices);assert sf['hits'];source_fits.append(sf)
        af=fit(maps,nodes,action,choices);actual.append(af)
        print('kind',kind,'Bchoices',len(choices),'roots',len(af['records']),'source_hits',len(sf['hits']),'actual_hits',len(af['hits']),flush=True)
    inputs=dict(maps=maps,nodes=nodes,group=G,A=A,models=models,sources=sources)
    (HERE/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
    paths=[ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'run.py',HERE/'inputs.json']
    result=dict(sources=source_fits,actual=actual,seconds=time.monotonic()-start,
                hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in paths})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('DONE',result['seconds'],flush=True)
if __name__=='__main__':main()
