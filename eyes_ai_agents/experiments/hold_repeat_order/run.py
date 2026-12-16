import hashlib
import itertools
import json
import random
from collections import deque
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
WINDOWS=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34),(0,33,1,33,17)]


def object_hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def analyze(rows,m,h,count):
    L=83-m;positions=[(p,i) for p,row in enumerate(rows) for i in range(len(row))]
    parent={x:x for x in positions};equalities=[]
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    def join(a,b,kind):
        equalities.append(dict(left=list(a),right=list(b),kind=kind))
        parent[root(a)]=root(b)
    for a,s,b,t,n in WINDOWS[:count]:
        for i in range(1,n):
            join((a,s+i-h),(b,t+i-h),'window')
    repeats=[]
    for p,row in enumerate(rows):
        last={}
        for t,c in enumerate(row):
            if c in last:
                u=last[c];g=t-u
                assert g>=2
                repeats.append((p,u,t,g))
                if g==2:
                    join((p,u),(p,u+1),'xyx')
            last[c]=t
    groups={}
    for x in positions:
        groups.setdefault(root(x),[]).append(x)
    components=sorted(groups.values(),key=lambda g:g[0]);col={x:i for i,g in enumerate(components) for x in g}
    edges=[];graph={j:[] for j in range(len(components))};indegree=[0]*len(components)
    for p,u,t,g in repeats:
        if g<=L-m+1:
            a,b=col[p,u],col[p,t]
            j=len(edges);edges.append(dict(source=a,target=b,cells=[[p,u],[p,t]],gap=g))
            graph[a].append((b,j));indegree[b]+=1
    queue=deque(i for i,d in enumerate(indegree) if d==0);order=[];distance=[0]*len(components);previous={}
    while queue:
        a=queue.popleft();order.append(a)
        for b,j in graph[a]:
            if distance[b]<distance[a]+1:
                distance[b]=distance[a]+1;previous[b]=(a,j)
            indegree[b]-=1
            if indegree[b]==0:
                queue.append(b)
    if len(order)<len(components):
        # DFS restricted to cyclic remainder, with explicit edge-stack witness.
        color={};stack=[];cycle=None
        def visit(a):
            nonlocal cycle
            color[a]=1
            for b,j in graph[a]:
                if color.get(b,0)==1:
                    start=next(k for k,(x,_) in enumerate(stack) if x==b) if b!=a else len(stack)
                    cycle=[edge for _,edge in stack[start:]]+[j]
                    return True
                if not color.get(b,0):
                    stack.append((a,j))
                    if visit(b):
                        return True
                    stack.pop()
            color[a]=2
            return False
        for a in graph:
            if not color.get(a,0) and visit(a):
                break
        assert cycle is not None
        result=dict(status='STRICT_CYCLE',edge_indices=cycle)
    else:
        end=max(range(len(distance)),key=distance.__getitem__);path=[];p=end
        while p in previous:
            p,j=previous[p];path.append(j)
        path.reverse()
        result=dict(status='RANGE_CONTRADICTION' if distance[end]>=m else 'UNRESOLVED',
                    longest_strict_path=distance[end],edge_indices=path)
    return dict(equalities=equalities,components=components,edges=edges,result=result)


def emit(initial,m,codes):
    L=len(initial)-m;A=initial[:L];H=initial[L:];out=[]
    for p in codes:
        out.append(A[p]);A[p],H[p]=H[p],A[p];A=A[1:]+A[:1]
    return out


def tiny():
    checked=0
    for n in range(3,7):
        for m in range(1,n//2+1):
            L=n-m
            for codes in itertools.product(range(m),repeat=6):
                out=emit(list(range(n)),m,codes);last={}
                for t,c in enumerate(out):
                    if c in last:
                        u=last[c];g=t-u
                        if g<=L-m+1:
                            assert 1<=codes[u]-codes[t]<=g-1
                        if g==2:
                            assert codes[u+1]==codes[u] and codes[t]==(codes[u]-1)%L
                            if m<L:
                                assert codes[t]==codes[u]-1
                    last[c]=t
                checked+=1
    return checked


def plant(seed,m,h,lengths):
    rng=random.Random(seed);initial=rng.sample(range(83),83)
    positions=[(p,i) for p,n in enumerate(lengths) for i in range(n)]
    parent={x:x for x in positions}
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    for a,s,b,t,n in WINDOWS:
        for i in range(1,n):
            parent[root((a,s+i-h))]=root((b,t+i-h))
    code={root(x):rng.randrange(m) for x in positions}
    inputs=[[code[root((p,i))] for i in range(n)] for p,n in enumerate(lengths)]
    rows=[emit(initial,m,row) for row in inputs]
    model=analyze(rows,m,h,4)
    for eq in model['equalities']:
        a,i=eq['left'];b,j=eq['right'];assert inputs[a][i]==inputs[b][j]
    for e in model['edges']:
        (a,i),(b,j)=e['cells'];assert inputs[a][i]>inputs[b][j]
    assert model['result']['status']=='UNRESOLVED'
    return dict(seed=seed,m=m,h=h,source_sha256=object_hash(rows),input_sha256=object_hash(inputs),
                key_sha256=object_hash(initial),result=model['result'])


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert len(full)==9 and sum(map(len,full.values()))==1036
    raw=[full[p] for p in NAMES];checks=tiny();controls=[];results=[]
    for h,minimum in [(0,37),(1,33)]:
        for m in range(minimum,42):
            controls.append(plant(630000+100*h+m,m,h,[len(row)-h for row in raw]))
            for count in (3,4):
                model=analyze([row[h:] for row in raw],m,h,count)
                results.append(dict(m=m,h=h,window_count=count,**model))
                print(h,m,count,model['result'],flush=True)
    files=[ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__)]
    out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
             coordinates='zero-based header-inclusive half-open; local time=raw-h',
             full_corpus_symbols=1036,tiny_words=checks,controls=controls,results=results)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
