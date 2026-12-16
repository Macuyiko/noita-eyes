import collections,hashlib,itertools,json,math,random,time
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda v:json.dumps(v,sort_keys=True,separators=(',',':')).encode()

def maximum_clique(adj,seconds=10):
    deadline=time.monotonic()+seconds;best=[]
    def visit(clique,candidates):
        nonlocal best
        if time.monotonic()>deadline:raise TimeoutError
        if len(clique)>len(best):best=clique[:]
        while candidates:
            if len(clique)+len(candidates)<=len(best):return
            v=min(candidates);candidates.remove(v)
            visit(clique+[v],candidates & adj[v])
    try:visit([],set(adj));return best,'OPTIMUM'
    except TimeoutError:return best,'UNKNOWN_OPTIMUM_TIMEOUT'

def graph(rows):
    occurrences={}
    for n,row in rows.items():
        for t,(a,b) in enumerate(zip(row,row[1:])):
            assert a!=b
            occurrences.setdefault((a,b),[]).append([n,t,t+2])
    pairs=sorted((a,b) for a,b in occurrences if a<b and (b,a) in occurrences)
    adj={v:set() for v in range(83)}
    for a,b in pairs:adj[a].add(b);adj[b].add(a)
    return adj,[dict(a=a,b=b,forward=occurrences[a,b],reverse=occurrences[b,a]) for a,b in pairs]

def bounds(adj):
    vertex=max(adj,key=lambda v:(len(adj[v]),-v));degree=len(adj[vertex])
    clique,status=maximum_clique(adj)
    k=len(clique)
    return dict(vertex=vertex,neighbors=sorted(adj[vertex]),degree=degree,degree_bound=math.ceil((degree+82)/2),
                clique=clique,clique_status=status,clique_bound=83-83//k)

# Before target: physical tiny circles; maximal reciprocal graphs dominate subgraphs.
tiny_count=0
for n in range(3,8):
    for tail in itertools.permutations(range(1,n)):
        order=[0,*tail];pos={v:i for i,v in enumerate(order)}
        for L in range(1,n):
            adj={v:{w for w in order if v!=w and (pos[w]-pos[v])%n<=L and (pos[v]-pos[w])%n<=L} for v in order}
            for v in order:assert len(adj[v])<=max(0,2*L-n+1)
            clique,_=maximum_clique(adj)
            if len(clique)>1:assert len(clique)*(n-L)<=n
            # Independent subset max clique for all these tiny physical graphs.
            brute=max(len(s) for k in range(1,n+1) for s in itertools.combinations(order,k) if all(b in adj[a] for a,b in itertools.combinations(s,2)))
            assert len(clique)==brute;tiny_count+=1

raw=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(raw)['full']
assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
assert sum(map(len,rows.values()))==1036
controls=[]
for L in (42,63):
    rng=random.Random(28000+L);order=list(range(83));rng.shuffle(order); walks={};steps={}
    for n,row in rows.items():
        pos=rng.randrange(83);walk=[order[pos]];moves=[]
        for _ in row[1:]:
            move=rng.randint(1,L);pos=(pos+move)%83;walk.append(order[pos]);moves.append(move)
        walks[n]=walk;steps[n]=moves
    adj,_=graph(walks);bound=bounds(adj)
    assert bound['degree_bound']<=L and bound['clique_bound']<=L
    controls.append(dict(L=L,order=order,walks=walks,steps=steps,bounds=bound,key_sha256=sha(dump(order)),input_sha256=sha(dump(steps))))
adj,edges=graph(rows);actual=bounds(adj)
result=dict(corpus_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),
            tiny_cases=tiny_count,controls=controls,actual=actual,edges=edges,
            interpretation='Necessary lower bounds only, conditional on fixed83wheel and bounded forward motion; no alphabet size, plaintext, key or compatibility inferred.')
(P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(tiny_cases=tiny_count,actual=actual,edge_count=len(edges)),indent=2))
