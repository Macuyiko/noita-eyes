import collections,hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def add(a,b):return (a%3+b%3)%3+3*((a//3+b//3)%3)
def neg(a):return (-a%3)%3+3*((-(a//3))%3)
def mul(a,b):return (a%3*(b%3)+2*(a//3)*(b//3))%3+3*((a%3*(b//3)+(a//3)*(b%3))%3)
INV={a:next(b for b in range(1,9)if mul(a,b)==1)for a in range(1,9)}
def product(g,h):return mul(g[0],h[0]),add(mul(g[0],h[1]),g[1])
G=list(itertools.product(range(1,9),range(9)))
def inverse(g):return INV[g[0]],neg(mul(INV[g[0]],g[1]))
def order(g):
    x=(1,0)
    for n in range(1,73):
        x=product(x,g)
        if x==(1,0):return n
    raise AssertionError('bad group')
PRIMITIVE=[a for a in range(1,9)if order((a,0))==8]
POINTS=[];LOOKUP={}
for a in range(1,9):
    unseen=set(range(9))
    while unseen:
        b=min(unseen);line={add(b,mul(a,t))for t in (0,1,2)};idx=len(POINTS);POINTS.append((a,b))
        for d in line:LOOKUP[(a,d)]=idx
        unseen-=line
def action(g):return [LOOKUP[product(g,h)]for h in POINTS]
def maps_from(rows):
    result=[]
    for a,s,e,b,t in [('E4',68,102,'W4',71),('W1',29,57,'E2',34)]:
        pairs=list(zip(rows[a][s:e],rows[b][t:t+e-s]));m=dict(pairs)
        assert len(set(m.values()))==len(m)and all(m[x]==y for x,y in pairs);result.append(m)
    return result
def component(maps,root):
    adj=collections.defaultdict(set)
    for m in maps:
        for x,y in m.items():adj[x].add(y);adj[y].add(x)
    seen={root};todo=[root]
    for x in todo:
        for y in sorted(adj[x]-seen):seen.add(y);todo.append(y)
    return sorted(seen)
def pair_paths(maps,start):
    ops=[]
    for m in maps:ops.extend([m,{y:x for x,y in m.items()}])
    paths={tuple(start):[]};todo=[tuple(start)]
    for x,y in todo:
        for i,g in enumerate(ops):
            if x in g and y in g:
                nxt=(g[x],g[y])
                if nxt not in paths:paths[nxt]=paths[(x,y)]+[i];todo.append(nxt)
    return [dict(end=list(pair),word=word)for pair,word in sorted(paths.items())if pair[0]==start[0]]
def fit(maps,nodes,root):
    ops=[]
    for m in maps:ops.extend([m,{y:x for x,y in m.items()}])
    receipts=[];hits=[]
    for a in PRIMITIVE:
        A=action((a,0));B=action((INV[a],1));perms=[A,[A.index(i)for i in range(24)],B,[B.index(i)for i in range(24)]]
        for qroot in range(24):
            q={root:qroot};used={qroot:root};todo=[root];failure=None
            for x in todo:
                for i,m in enumerate(ops):
                    if x not in m:continue
                    y=m[x];z=perms[i][q[x]]
                    if y in q:
                        if q[y]!=z:failure=dict(kind='edge',x=x,y=y,op=i,actual=q[y],required=z);break
                    elif z in used:failure=dict(kind='collision',x=x,y=y,other=used[z],op=i,point=z);break
                    else:q[y]=z;used[z]=y;todo.append(y)
                if failure:break
            rec=dict(a=a,root_point=qroot,assigned=q,failure=failure);receipts.append(rec)
            if failure is None:
                assert set(q)==set(nodes);hits.append(rec)
    return dict(receipts=receipts,hits=hits)
def fixture(nodes,seed,a,missing):
    rng=random.Random(seed);chart=dict(zip(nodes,rng.sample([p for p in range(24)if p!=missing],23)));index={v:k for k,v in chart.items()}
    r=rng.choice(G);ri=inverse(r);gens=[product(product(r,g),ri)for g in [(a,0),(INV[a],1)]]
    maps=[]
    for g in gens:
        p=action(g);maps.append({x:index[p[v]]for x,v in chart.items()if p[v]in index})
    assert component(maps,77)==nodes
    return dict(seed=seed,chart=chart,generators=gens,maps=maps,missing=missing)
def main():
    start=time.monotonic();rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    maps=maps_from(rows);nodes=component(maps,77);assert len(nodes)==23
    paths=pair_paths(maps,(77,22));assert len(paths)==3
    eligible=[]
    for A,B in itertools.product(G,repeat=2):
        if order(A)!=8 or order(product(A,B))!=3:continue
        normalized=[]
        for r in G:
            ri=inverse(r);AA=product(product(r,A),ri);BB=product(product(r,B),ri)
            if AA[1]==0 and BB==(INV[AA[0]],1):normalized.append(r)
        assert len(normalized)==1;eligible.append([A,B,normalized[0]])
    assert len(eligible)==288
    sources=[fixture(nodes,802000,PRIMITIVE[0],0),fixture(nodes,802001,PRIMITIVE[-1],23)]
    source_fits=[]
    for src in sources:
        f=fit(src['maps'],nodes,77);assert f['hits'];source_fits.append(f)
    actual=fit(maps,nodes,77)
    (HERE/'inputs.json').write_text(json.dumps(dict(maps=maps,nodes=nodes,points=POINTS,primitive=PRIMITIVE,sources=sources),indent=2)+'\n')
    result=dict(pair_paths=paths,eligible_pairs=eligible,sources=source_fits,actual=actual,seconds=time.monotonic()-start,
                hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in [ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'run.py',HERE/'inputs.json']})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(paths=paths,source_hits=[len(f['hits'])for f in source_fits],actual_hits=len(actual['hits']),seconds=result['seconds']),indent=2))
if __name__=='__main__':main()
