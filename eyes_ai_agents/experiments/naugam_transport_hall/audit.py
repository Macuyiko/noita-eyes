import hashlib
import importlib.util
import itertools
import json
import time
from collections import deque
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
spec=importlib.util.spec_from_file_location('frozen_tree',ROOT/'experiments/naugam_trie_recovery/audit.py')
A=importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
WORDS=A.WORDS; PARAM=(83,33,8,41)

def values(mask): return [j for j in range(mask.bit_length()) if mask>>j&1]

def filter_edges(dom,m):
    n=len(dom); match=[-1]*n; owner=[-1]*m
    for initial in range(n):
        queue=deque([initial]); visited={initial}; previous={}; free=None
        while queue and free is None:
            i=queue.popleft()
            for v in values(dom[i]):
                if v in previous: continue
                previous[v]=i
                if owner[v]<0: free=v; break
                if owner[v] not in visited: visited.add(owner[v]); queue.append(owner[v])
        if free is None: return None
        while free>=0:
            i=previous[free]; old=match[i]; owner[free]=i; match[i]=free; free=old
    # Balance all free values with a hub. Supported unmatched edges lie in
    # strongly connected components of this augmented residual graph.
    hub=n+m; graph=[[] for _ in range(hub+1)]
    for i,mask in enumerate(dom):
        for v in values(mask):
            if match[i]==v: graph[n+v].append(i)
            else: graph[i].append(n+v)
    for v in range(m):
        if owner[v]<0: graph[n+v].append(hub)
    graph[hub]=list(range(n))
    index={}; low={}; stack=[]; active=set(); component={}; counter=0
    def tarjan(v):
        nonlocal counter
        index[v]=low[v]=counter; counter+=1; stack.append(v); active.add(v)
        for w in graph[v]:
            if w not in index: tarjan(w); low[v]=min(low[v],low[w])
            elif w in active: low[v]=min(low[v],index[w])
        if low[v]==index[v]:
            while True:
                w=stack.pop(); active.remove(w); component[w]=v
                if w==v: break
    for v in range(hub+1):
        if v not in index: tarjan(v)
    return [sum(1<<v for v in values(mask) if match[i]==v or component[i]==component[n+v]) for i,mask in enumerate(dom)]

def micro():
    checked=0
    for n,m in [(1,1),(2,2),(3,3),(2,3)]:
        for domains in itertools.product(range(1,1<<m),repeat=n):
            allowed=[0]*n; exists=False
            for assignment in itertools.permutations(range(m),n):
                if all(domains[i]>>v&1 for i,v in enumerate(assignment)):
                    exists=True
                    for i,v in enumerate(assignment): allowed[i]|=1<<v
            assert filter_edges(domains,m)==(allowed if exists else None)
            checked+=1
    return checked

def reconstruct(rows,param,words):
    p,d,s,k=param; tr=A.trie(rows); variables=sorted((v,c) for v,cs in enumerate(tr['live']) for c in cs)
    adjacency={q:set() for q in variables}
    for a,u,b,v,l in words:
        forward={}; backward={}
        for x,y in zip(rows[a][u+1:u+l],rows[b][v+1:v+l]):
            assert forward.setdefault(x,y)==y and backward.setdefault(y,x)==x
        for j in range(1,l+1):
            left=tr['paths'][a][u+j-1]; right=tr['paths'][b][v+j-1]
            for x,y in forward.items():
                q,r=(left,x),(right,y)
                if q in adjacency and r in adjacency: adjacency[q].add(r); adjacency[r].add(q)
    groups={}; members=[]
    for q in variables:
        if q in groups: continue
        stack=[q]; found={q}
        while stack:
            for r in adjacency[stack.pop()]:
                if r not in found: found.add(r); stack.append(r)
        i=len(members); members.append(found)
        for r in found: groups[r]=i
    dom=[(1<<p)-1 for _ in members]; cliques=[]; constraints={}
    selected=[sum(1<<b for b in range(p) if a<k and b==(a+d+s)%p) for a in range(p)]
    other=[sum(1<<b for b in range(p) if b==(a+s)%p or (a-d)%p<k and b==(a-d+s)%p) for a in range(p)]
    matrices={}
    for selected_flag,matrix in [(True,selected),(False,other)]:
        matrices[selected_flag,False]=matrix
        matrices[selected_flag,True]=[sum(1<<a for a in range(p) if matrix[a]>>b&1) for b in range(p)]
    for v,cs in enumerate(tr['live']):
        clique=[groups[v,c] for c in sorted(cs)]; assert len(set(clique))==len(clique)
        if len(clique)>1: cliques.append(clique)
    for w in range(1,len(tr['parent'])):
        v,c=tr['parent'][w]; dom[groups[v,c]]&=(1<<k)-1
        for other_card in tr['live'][w]:
            a,b=groups[v,other_card],groups[w,other_card]; reverse=a>b
            pair=tuple(sorted((a,b))); matrix=matrices[other_card==c,reverse]
            if pair not in constraints: constraints[pair]=matrix[:]
            else: constraints[pair]=[x&y for x,y in zip(constraints[pair],matrix)]
    packed=[]
    for (a,b),matrix in sorted(constraints.items()):
        transpose=[sum(1<<i for i,mask in enumerate(matrix) if mask>>j&1) for j in range(p)]
        packed.append((a,b,matrix,transpose))
    return tr,groups,dom,cliques,packed

def check(rows,param,words,result,key=None):
    start=time.monotonic(); tr,groups,dom,cliques,edges=reconstruct(rows,param,words); p,d,s,k=param
    assert result['input_sha256']==A.digest(rows) and result['parameter']==list(param) and result['words']==[list(w) for w in words]
    initial=sum(map(int.bit_count,dom)); rounds=0; physical={}
    if key is not None:
        assert A.digest(key)==result['key_sha256']
        for row,path in zip(rows,tr['paths']):
            deck=key[:]; node=0
            for c,w in zip(row,path):
                for card in tr['live'][node]:
                    group=groups[node,card]; position=deck.index(card)
                    assert physical.setdefault(group,position)==position
                h=deck.index(c); assert h<k; j=(h+d)%p
                deck[h],deck[j]=deck[j],deck[h]; deck=deck[-s:]+deck[:-s] if s else deck; node=w
    while True:
        rounds+=1; previous=dom[:]
        for a,b,forward,backward in edges:
            if a==b: dom[a]=sum(1<<i for i in values(dom[a]) if forward[i]>>i&1)
            else:
                dom[a]=sum(1<<i for i in values(dom[a]) if forward[i]&dom[b])
                dom[b]=sum(1<<j for j in values(dom[b]) if backward[j]&dom[a])
            assert dom[a] and dom[b]
        for clique in cliques:
            filtered=filter_edges([dom[i] for i in clique],p); assert filtered is not None
            for i,allowed in zip(clique,filtered): dom[i]=allowed
        assert all(dom[i]>>position&1 for i,position in physical.items())
        if dom==previous: break
        assert time.monotonic()-start<600
    assert result['status']=='CONSISTENT' and result['domain_sha256']==A.digest(dom)
    assert result['initial_mass']==initial and result['final_mass']==sum(map(int.bit_count,dom))
    return dict(seconds=time.monotonic()-start,rounds=rounds,domain_sha256=A.digest(dom),final_mass=sum(map(int.bit_count,dom)),known_positions=len(physical))

def main():
    receipt=json.loads((HERE/'result.json').read_bytes())
    for path,h in receipt['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    graphs=micro(); print('independent matching micro-oracle PASS',graphs,flush=True)
    saved=json.loads((ROOT/'experiments/naugam_word_transport/preflight.json').read_bytes())['cases']; tiny=json.loads((HERE/'preflight.json').read_bytes())
    checked=valid=0
    for case,record in zip(saved,tiny['tiny_cases']):
        param=case['parameter']; count=0
        for key in itertools.permutations(range(param[0])):
            checked+=1; ops,_=A.decode(case['rows'],list(key),param)
            if ops is not None and all(ops[a][u+1:u+l]==ops[b][v+1:v+l] for a,u,b,v,l in case['words']):
                copy=dict(record['result'],key_sha256=A.digest(list(key)))
                check(case['rows'],param,case['words'],copy,list(key)); count+=1
        assert count==record['valid_keys_preserved']==case['valid_key_count']; valid+=count
    assert checked==tiny['candidates']==30960 and valid==tiny['valid_keys_preserved']==15
    print('tiny physical keys PASS',checked,valid,flush=True); controls=[]
    for item in json.loads((HERE/'controls.json').read_bytes()):
        src=json.loads((ROOT/'experiments'/item['source']/'source.json').read_bytes())
        r=check(src['rows'],PARAM,WORDS,item['result'],src['key']); controls.append(r); print('independent control PASS',item['source'],r,flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; raw=[full[n] for n in A.NAMES]; assert sum(map(len,raw))==1036
    target=check([row[1:] for row in raw],PARAM,WORDS,json.loads((HERE/'target.json').read_bytes()))
    out=dict(status='PASS',micrographs=graphs,exhaustive_keys=checked,valid_keys_preserved=valid,controls=controls,target=target,
        receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))

if __name__=='__main__': main()
