import hashlib
import importlib.util
import itertools
import json
import time
from collections import deque
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
HELPER=ROOT/'experiments/naugam_word_transport/audit.py'
spec=importlib.util.spec_from_file_location('frozen_word_relations',HELPER)
A=importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
digest=A.A.digest; WORDS=A.WORDS; PARAM=(83,33,8,41)

def bits(mask):
    while mask:
        low=mask&-mask; yield low.bit_length()-1; mask-=low

def matching_filter(dom,m):
    n=len(dom); owner=[-1]*m; assigned=[-1]*n
    def augment(i,seen):
        for v in bits(dom[i]):
            if v in seen: continue
            seen.add(v)
            if owner[v]<0 or augment(owner[v],seen):
                owner[v]=i; assigned[i]=v; return True
        return False
    for i in sorted(range(n),key=lambda q:dom[q].bit_count()):
        if not augment(i,set()): return None
    graph=[[] for _ in range(n+m)]; reverse=[[] for _ in graph]
    for i,mask in enumerate(dom):
        for v in bits(mask):
            a,b=(n+v,i) if assigned[i]==v else (i,n+v)
            graph[a].append(b); reverse[b].append(a)
    seen=set(); order=[]
    def visit(v):
        seen.add(v)
        for w in graph[v]:
            if w not in seen: visit(w)
        order.append(v)
    for v in range(n+m):
        if v not in seen: visit(v)
    component={}
    for v in reversed(order):
        if v in component: continue
        stack=[v]; component[v]=v
        while stack:
            for w in reverse[stack.pop()]:
                if w not in component: component[w]=v; stack.append(w)
    reaches={n+v for v in range(m) if owner[v]<0}; stack=list(reaches)
    while stack:
        for w in reverse[stack.pop()]:
            if w not in reaches: reaches.add(w); stack.append(w)
    return [sum(1<<v for v in bits(mask) if assigned[i]==v or component[i]==component[n+v] or n+v in reaches) for i,mask in enumerate(dom)]

def relations(p,d,s,k):
    selected=[(1<<((a+d+s)%p)) if a<k else 0 for a in range(p)]
    partner={(h+d)%p for h in range(k)}
    other=[(1<<((a+s)%p))|((1<<((a-d+s)%p)) if a in partner else 0) for a in range(p)]
    def inverse(rows): return [sum(1<<a for a,row in enumerate(rows) if row>>b&1) for b in range(p)]
    base=[selected,other,inverse(selected),inverse(other)]; out={}
    for flags in range(1,16):
        matrix=[]
        for a in range(p):
            row=(1<<p)-1
            for i in range(4):
                if flags>>i&1: row &= base[i][a]
            matrix.append(row)
        out[flags]=(matrix,inverse(matrix))
    return out

def build(rows,param,words):
    p,d,s,k=param; tr=A.A.trie(rows); live=tr['live']; pairs=A.links(rows,tr,words)
    if pairs is None: return None,dict(status='WORD_MAP_CONFLICT')
    qs=[(v,c) for v,cs in enumerate(live) for c in sorted(cs)]; indices={q:i for i,q in enumerate(qs)}; parent=list(range(len(qs)))
    def root(i):
        while parent[i]!=i: parent[i]=parent[parent[i]]; i=parent[i]
        return i
    for a,b in pairs:
        x,y=root(indices[a]),root(indices[b]); parent[max(x,y)]=min(x,y)
    ids={q:i for i,q in enumerate(sorted({root(i) for i in range(len(qs))}))}
    classes={q:ids[root(i)] for q,i in indices.items()}; dom=[(1<<p)-1 for _ in ids]; cliques=[]; edges={}
    for v,cs in enumerate(live):
        clique=[classes[v,c] for c in sorted(cs)]
        if len(clique)!=len(set(clique)): return None,dict(status='OCCUPANCY_COLLISION',node=v)
        if len(clique)>1: cliques.append((v,clique))
    for w in range(1,len(tr['parent'])):
        v,eye=tr['parent'][w]; dom[classes[v,eye]]&=(1<<k)-1
        for c in sorted(live[w]):
            a,b=classes[v,c],classes[w,c]; flag=1 if c==eye else 2
            if a>b: a,b=b,a; flag<<=2
            edges[a,b]=edges.get((a,b),0)|flag
    profile=dict(state_card_variables=len(qs),quotient_variables=len(dom),word_links=len(pairs),binary_pairs=len(edges),cliques=len(cliques),tree_edges=len(tr['parent'])-1)
    return (tr,classes,dom,cliques,edges),profile

def propagate(rows,param,words,key=None,budget=600):
    start=time.monotonic(); built,profile=build(rows,param,words)
    common=dict(input_sha256=digest(rows),parameter=param,words=words,budget=budget,profile=profile)
    if built is None: return dict(**common,status=profile['status'],seconds=time.monotonic()-start)
    tr,classes,dom,cliques,edges=built; p,d,s,k=param; matrices=relations(*param)
    initial=sum(mask.bit_count() for mask in dom); physical=None
    if key is not None:
        ops,known=A.A.decode(rows,key,param,True); assert ops is not None
        for a,u,b,v,l in words: assert ops[a][u+1:u+l]==ops[b][v+1:v+l]
        physical={}
        for (v,c),i in classes.items():
            value=(known[v][c]+tr['depth'][v]*s)%p
            if i in physical: assert physical[i]==value
            physical[i]=value
    trace=[]; rounds=0; last_print=start
    while True:
        rounds+=1; before=sum(mask.bit_count() for mask in dom); changed=False; failure=None
        for (a,b),flags in sorted(edges.items()):
            forward,backward=matrices[flags]
            if a==b:
                da=sum(1<<i for i in bits(dom[a]) if forward[i]>>i&1); db=da
            else:
                da=sum(1<<i for i in bits(dom[a]) if forward[i]&dom[b])
                db=sum(1<<j for j in bits(dom[b]) if backward[j]&da)
            if da!=dom[a] or db!=dom[b]: changed=True; dom[a]=da; dom[b]=db
            if not da or not db: failure=dict(kind='BINARY',classes=[a,b],flags=flags); break
        if failure is None:
            for v,clique in cliques:
                filtered=matching_filter([dom[i] for i in clique],p)
                if filtered is None: failure=dict(kind='HALL',node=v,classes=clique); break
                for i,allowed in zip(clique,filtered):
                    if allowed!=dom[i]: dom[i]=allowed; changed=True
                if time.monotonic()-start>budget: failure=dict(kind='BUDGET'); break
        if physical is not None: assert all(dom[i]>>value&1 for i,value in physical.items()),'known physical key removed'
        after=sum(mask.bit_count() for mask in dom); trace.append(dict(round=rounds,before=before,after=after,failure=failure))
        if failure or not changed: break
        if time.monotonic()-last_print>25: print('propagation',rounds,after,flush=True); last_print=time.monotonic()
    status='INCOMPLETE' if failure and failure['kind']=='BUDGET' else 'CONTRADICTION' if failure else 'CONSISTENT'
    result=dict(**common,status=status,seconds=time.monotonic()-start,initial_mass=initial,final_mass=sum(mask.bit_count() for mask in dom),rounds=rounds,
        trace=trace,domain_sha256=digest(dom),singleton_classes=sum(mask.bit_count()==1 for mask in dom),failure=failure,
        known_key_preserved=physical is not None,key_sha256=digest(key) if key is not None else None)
    return result

def micro():
    graphs=0
    for n,m in [(1,1),(2,2),(3,3),(2,3)]:
        for dom in itertools.product(range(1,1<<m),repeat=n):
            supported=[0]*n; count=0
            for assignment in itertools.permutations(range(m),n):
                if all(dom[i]>>v&1 for i,v in enumerate(assignment)):
                    count+=1
                    for i,v in enumerate(assignment): supported[i]|=1<<v
            filtered=matching_filter(dom,m)
            assert filtered==(supported if count else None),(dom,filtered,supported)
            graphs+=1
    return graphs

def save(name,obj): (HERE/name).write_text(json.dumps(obj,indent=2)+'\n')

def main():
    graph_count=micro(); print('matching micrographs PASS',graph_count,flush=True)
    saved=json.loads((ROOT/'experiments/naugam_word_transport/preflight.json').read_bytes())['cases']; tiny=[]; candidates=valid=0
    for case in saved:
        rows,param,words=case['rows'],case['parameter'],case['words']; r=propagate(rows,param,words); preserved=0
        for key in itertools.permutations(range(param[0])):
            candidates+=1; ops,_=A.A.decode(rows,list(key),param)
            if ops is not None and all(ops[a][u+1:u+l]==ops[b][v+1:v+l] for a,u,b,v,l in words):
                check=propagate(rows,param,words,list(key)); assert check['status']=='CONSISTENT' and check['domain_sha256']==r['domain_sha256']; preserved+=1
        assert preserved==case['valid_key_count']; valid+=preserved; tiny.append(dict(result=r,valid_keys_preserved=preserved))
    save('preflight.json',dict(micrographs=graph_count,tiny_cases=tiny,candidates=candidates,valid_keys_preserved=valid)); print('tiny keys PASS',candidates,valid,flush=True)
    controls=[]
    for name in ['naugam_slot_arrays','naugam_word_transport']:
        src=json.loads((ROOT/'experiments'/name/'source.json').read_bytes()); r=propagate(src['rows'],PARAM,WORDS,src['key'])
        assert r['status']=='CONSISTENT'; controls.append(dict(source=name,result=r)); print('control',name,r['seconds'],r['final_mass'],flush=True)
    save('controls.json',controls)
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; raw=[corpus[n] for n in A.A.NAMES]; assert sum(map(len,raw))==1036
    target=propagate([row[1:] for row in raw],PARAM,WORDS); save('target.json',target); print('target',target['status'],target['seconds'],target['initial_mass'],target['final_mass'],flush=True)
    paths=[ROOT/'data/corpus.json',HELPER,ROOT/'experiments/naugam_trie_recovery/audit.py',HERE/'PLAN.md',Path(__file__),HERE/'preflight.json',HERE/'controls.json',HERE/'target.json']
    paths += [ROOT/'experiments'/name/'source.json' for name in ['naugam_slot_arrays','naugam_word_transport']]
    save('result.json',dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}))

if __name__=='__main__': main()
