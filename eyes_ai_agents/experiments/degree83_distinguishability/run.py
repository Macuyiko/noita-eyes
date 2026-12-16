from pathlib import Path
from collections import deque
import hashlib,itertools,json,time

P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def prefix_graph(plain,raw):
    alphabet=sorted(set(''.join(plain.values())));ids={c:i+1 for i,c in enumerate(alphabet)}
    trie={};edges=[];ancestry=[None];ends={};equal=[]
    for n,text in plain.items():
        assert len(text)==len(raw[n]);ends[n]=[0]
        for t in range(1,len(text)):
            at=0
            for c in reversed(text[1:t+1]):
                label=-ids[c];key=at,label
                if key not in trie:
                    new=len(ancestry);ancestry.append([at,label]);trie[key]=new
                    edges.extend([[at,label,new],[new,-label,at]])
                at=trie[key]
            ends[n].append(at)
        previous={}
        for t,c in enumerate(raw[n]):
            if c in previous:equal.append([n,previous[c],t])
            previous[c]=t
    return alphabet,edges,ancestry,ends,equal

def folded(edges,n,equal,ends):
    assert n<=100000;parents=list(range(n));rank=[0]*n;merges=[];start=time.monotonic()
    def root(x):
        while parents[x]!=x:parents[x]=parents[parents[x]];x=parents[x]
        return x
    def join(a,b):
        a,b=root(a),root(b)
        if a==b:return
        if rank[a]<rank[b]:a,b=b,a
        parents[b]=a
        if rank[a]==rank[b]:rank[a]+=1
    for name,s,t in equal:join(ends[name][s],ends[name][t])
    for passes in range(1,1001):
        if time.monotonic()-start>60:raise TimeoutError('fold')
        seen={};changed=False
        for i,(a,l,b) in enumerate(edges):
            key=root(a),l
            if key in seen:
                j=seen[key]
                if root(b)!=root(edges[j][2]):merges.append([j,i]);join(b,edges[j][2]);changed=True
            else:seen[key]=i
        if not changed:break
    else:raise TimeoutError('passes')
    roots=[root(x) for x in range(n)];adj={}
    for a,l,b in edges:
        key=roots[a],l
        assert key not in adj or adj[key]==roots[b];adj[key]=roots[b]
    return dict(roots=roots,merges=merges,passes=passes,edges=[[a,l,b] for (a,l),b in sorted(adj.items())])

def inequalities(raw,ends,roots,edges):
    adjacency={}
    for a,l,b in edges:adjacency.setdefault(a,{})[l]=b
    proofs=[];known={};start=time.monotonic();limited=False
    def add(a,b,proof):
        assert a!=b
        key=tuple(sorted((a,b)))
        if key not in known:
            if len(known)>=500000:return False
            known[key]=len(proofs);proofs.append(dict(pair=list(key),**proof))
        return True
    for name,row in raw.items():
        for s in range(len(row)):
            for t in range(s+1,len(row)):
                if row[s]!=row[t]:
                    if not add(roots[ends[name][s]],roots[ends[name][t]],{'base':[name,s,t]}):limited=True
    at=0
    while at<len(proofs) and not limited:
        if time.monotonic()-start>60:limited=True;break
        a,b=proofs[at]['pair'];da=adjacency.get(a,{});db=adjacency.get(b,{})
        for label in sorted(da.keys()&db.keys()):
            if not add(da[label],db[label],{'parent':at,'label':label}):limited=True;break
        at+=1
    return dict(proofs=proofs,expanded=at,limited=limited)

def clique(proofs):
    adj={}
    for proof in proofs:
        a,b=proof['pair'];adj.setdefault(a,set()).add(b);adj.setdefault(b,set()).add(a)
    starts=sorted(adj,key=lambda v:(-len(adj[v]),v))[:128];best=[];tested=0;start=time.monotonic()
    for v in starts:
        if time.monotonic()-start>30:break
        current=[v];candidates=adj[v].copy()
        while candidates:
            w=max(candidates,key=lambda x:(len(adj[x]),-x));current.append(w);candidates &= adj[w]
        if len(current)>len(best):best=current
        tested+=1
        if len(best)>=84:break
    return dict(vertices=best,size=len(best),starts=tested,limited=tested<len(starts) and len(best)<84)

def analyze(plain,raw):
    alphabet,edges,ancestry,ends,eq=prefix_graph(plain,raw)
    graph=folded(edges,len(ancestry),eq,ends);neq=inequalities(raw,ends,graph['roots'],graph['edges']);bound=clique(neq['proofs'])
    return dict(alphabet=alphabet,initial_vertices=len(ancestry),ends=ends,equalities=eq,graph=graph,inequalities=neq,clique=bound,
                status='REJECT_DEGREE83' if bound['size']>=84 else 'UNKNOWN')

def main():
    # Explicit clique recovery controls, not cipher plants.
    for n in [83,84]:
        proofs=[dict(pair=[a,b]) for a in range(n) for b in range(a+1,n)]
        assert clique(proofs)['size']==n
    tiny=0
    for n in [3,4]:
        for gs in itertools.product(list(itertools.permutations(range(n))),repeat=2):
            edges=[]
            for j,g in enumerate(gs):
                for x in range(n):edges.extend([[x,-j-1,g[x]],[g[x],j+1,x]])
            roots=list(range(n));neq=inequalities({'toy':[0,1]}, {'toy':[0,1]},roots,edges)
            assert all(a!=b for a,b in [p['pair'] for p in neq['proofs']]);tiny+=1
    assert tiny==612
    cp=R/'data/corpus.json';full=json.loads(cp.read_text())['full'];assert sum(map(len,full.values()))==1036
    pp=R/'experiments/book_arbitrary_iv/result.json';prior=json.loads(pp.read_text(encoding='utf-8'));cal=prior['calibration']
    calplain={n:cal['pool']['plant_'+n] for n in cal['raw']};calresult=analyze(calplain,cal['raw'])
    known=json.loads((R/'experiments/source_word_traces/result.json').read_text())['calibration']['permutations']
    alphabet,edges,ancestry,ends,eq=prefix_graph(calplain,cal['raw']);points=[0]*len(ancestry)
    for v,pair in enumerate(ancestry):
        if pair is None:continue
        parent,label=pair;g=known[alphabet[abs(label)-1]]
        points[v]=g[points[parent]] if label<0 else g.index(points[parent])
    for name,text in calplain.items():
        frame=[cal['initials'][name][x] for x in known[text[0]]]
        assert [frame[points[v]] for v in ends[name]]==cal['raw'][name]
    colors={}
    for v,root in enumerate(calresult['graph']['roots']):
        assert root not in colors or colors[root]==points[v];colors[root]=points[v]
    assert all(colors[a]!=colors[b] for a,b in [p['pair'] for p in calresult['inequalities']['proofs']])
    assert calresult['clique']['size']<=83;calresult['known_point_map']=points
    rp=R/'experiments/return_word_folding/result.json';old=json.loads(rp.read_text(encoding='utf-8'))
    ci=json.loads((R/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(full,next(c['full'] for c in ci['cases'] if c['name']=='control')))
    selected=[(new,src) for new,src in zip(old['cases'],prior['cases']) if new['result']['status']=='NO_FORCED_CONTRADICTION'];assert len(selected)==2
    cases=[]
    for new,src in selected:
        raw={n:row[1:] for n,row in (full if src['name']=='actual' else control).items()}
        try:got=analyze(src['result']['passages'],raw)
        except TimeoutError as e:got={'status':'UNKNOWN_RESOURCE','reason':str(e)}
        cases.append(dict(profile=src['profile'],name=src['name'],result=got))
        print(src['profile'],src['name'],got['status'],'clique',got.get('clique'),'inequalities',len(got.get('inequalities',{}).get('proofs',[])),flush=True)
    paths=[cp,pp,rp,R/'experiments/source_word_traces/result.json',R/'experiments/omission_actual/inputs.json',P/'PLAN.md',Path(__file__)]
    result=dict(hashes={str(p.relative_to(R)):sha(p) for p in paths},tiny_actions=tiny,calibration=calresult,cases=cases)
    (P/'result.json').write_text(json.dumps(result,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf-8')
if __name__=='__main__':main()
