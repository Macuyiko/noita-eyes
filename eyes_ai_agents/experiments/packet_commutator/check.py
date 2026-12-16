from pathlib import Path
import sys,itertools,random,hashlib,json
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT))
from eyes import load_corpus
def packet(n,a,b):
    return [(x+b if x<a else x-a if x<a+b else x) for x in range(n)]
def fit(n,actions,pairs):
    graph={};inv=[[f.index(x) for x in range(n)] for f in actions]
    for j,edges in enumerate(pairs):
        for x,y in edges:
            graph.setdefault(x,[]).append((y,actions[j]));graph.setdefault(y,[]).append((x,inv[j]))
    sets=[];todo=set(graph)
    while todo:
        x=min(todo);seen={x};nodes=[x]
        for v in nodes:
            for u,_ in graph[v]:
                if u not in seen:seen.add(u);nodes.append(u)
        todo-=seen;options=[]
        for origin in range(n):
            pos={x:origin};ok=True
            for v in nodes:
                for u,f in graph[v]:
                    y=f[pos[v]]
                    if pos.setdefault(u,y)!=y:ok=False;break
                if not ok:break
            if ok and len(set(pos.values()))==len(pos):
                options.append((sum(1<<u for u in pos.values()),pos))
        if not options:return None
        sets.append(options)
    def search(rem,used):
        if not rem:return {}
        opts=[[(m,p) for m,p in row if not (used&m)] for row in rem]
        j=min(range(len(opts)),key=lambda i:len(opts[i]))
        for mask,pos in opts.pop(j):
            w=search(opts,used|mask)
            if w is not None:return dict(w,**{})|pos
        return None
    partial=search(sets,0)
    if partial is None:return
    spare=iter(sorted(set(range(n))-set(partial.values())))
    return [partial[x] if x in partial else next(spare) for x in range(n)]
def validate(n,acts,data,pos):
    assert sorted(pos)==list(range(n))
    for f,edges in zip(acts,data,strict=True):assert all(f[pos[x]]==pos[y] for x,y in edges)
def run():
    rng=random.Random(1043)
    for n in [5,6,7]:
        for trial in range(12):
            acts=[[(x+1)%n for x in range(n)],packet(n,1,2)]
            chart=rng.sample(range(n),n);edges=[[(x,chart.index(f[chart[x]])) for x in rng.sample(range(n),3)] for f in acts]
            if trial%2:edges[1][0]=(edges[1][0][0],rng.randrange(n))
            expected=any(all(f[q[x]]==q[y] for f,E in zip(acts,edges) for x,y in E) for q in itertools.permutations(range(n)))
            q=fit(n,acts,edges);assert (q is not None)==expected
            if q:validate(n,acts,edges,q)
    c=load_corpus();result={}
    for trim in (0,1):
        G=list(zip(c['W1'][29+trim:57],c['E2'][34+trim:62]));S=list(zip(c['E1'][33+trim:50],c['W1'][33+trim:50]))
        rot=[(x+1)%83 for x in range(83)];tested=[]
        for size in range(2,83):
            wins=[]
            for a in range(1,size):
                f=packet(83,a,size-a);q=fit(83,[rot,f],[G,S]);tested.append([a,size-a,q is not None])
                if q is None:continue
                validate(83,[rot,f],[G,S],q)
                neq=[x for x in range(83) if rot[f[q[x]]]!=f[rot[q[x]]]]
                assert len(neq)==3
                wins.append(dict(a=a,b=size-a,chart=q,disagree=neq))
            if wins:break
        print(trim,size,[(w['a'],w['b']) for w in wins],flush=True)
        result[trim]=dict(tested=tested,wins=wins)
    (HERE/'result.json').write_text(json.dumps(result))
if __name__=='__main__':run()
