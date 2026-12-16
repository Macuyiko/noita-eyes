from pathlib import Path
import hashlib,itertools,json,random

P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text(encoding='utf-8'))
for name,digest in r['hashes'].items():assert sha(R/name)==digest
full=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,full.values()))==1036
prior=json.loads((R/'experiments/book_arbitrary_iv/result.json').read_text(encoding='utf-8'))
ci=json.loads((R/'experiments/omission_actual/inputs.json').read_text())
control=dict(zip(full,next(x['full'] for x in ci['cases'] if x['name']=='control')))

def edges_for(words):
    edges=[];count=1
    for word in words:
        chain=[0]+list(range(count,count+len(word)-1))+[0];count+=len(word)-1
        for a,label,b in zip(chain,word,chain[1:]):edges.extend([(a,label,b),(b,-label,a)])
    return edges,count

def read(adj,root,word):
    current=root;steps=[root]
    for label in word:
        if (current,label) not in adj:return None
        current=adj[current,label];steps.append(current)
    return steps if current==root else None

def certificate(words,graph):
    assert graph['status']=='FOLDED'
    edges,n=edges_for(words);assert n==graph['initial_vertices'] and n<=100000
    parents=list(range(n))
    def root(v):
        while parents[v]!=v:v=parents[v]
        return v
    for e1,e2 in graph['merges']:
        a,l,b=edges[e1];c,k,d=edges[e2]
        assert l==k and root(a)==root(c) and root(b)!=root(d)
        x,y=root(b),root(d);parents[max(x,y)]=min(x,y)
    canonical=[root(i) for i in range(n)];saved=graph['roots'];assert len(saved)==n
    assert all(0<=v<n and canonical[i]==canonical[v] for i,v in enumerate(saved))
    assert len(set(saved))==len(set(canonical))==graph['vertices']
    lookup={}
    for a,l,b in edges:
        key=canonical[a],l;value=canonical[b]
        assert key not in lookup or lookup[key]==value;lookup[key]=value
    reported={(canonical[a],l):canonical[b] for a,l,b in graph['edges']}
    assert reported==lookup and canonical[graph['root']]==canonical[0]
    assert 1<=graph['passes']<=1000
    return lookup,canonical[0],edges,canonical

def seeds_from(plain,rawfull):
    alphabet=sorted(set(''.join(plain.values())));ids={c:i+1 for i,c in enumerate(alphabet)}
    seeds=[];unique=set()
    for name,text in plain.items():
        previous={}
        for pos in range(1,len(rawfull[name])):
            c=rawfull[name][pos]
            if c in previous:
                before=previous[c];word=tuple(ids[ch] for ch in text[before:pos])
                if word not in unique:
                    unique.add(word);seeds.append(dict(panel=name,s=before-1,t=pos-1,word=list(word)))
            previous[c]=pos
    return alphabet,seeds

def inspect(plain,rawfull,saved):
    alphabet,seeds=seeds_from(plain,rawfull)
    assert saved['alphabet']==alphabet and saved['seeds']==seeds
    lookup,root,edges,canonical=certificate([s['word'] for s in seeds],saved['graph'])
    ids={c:i+1 for i,c in enumerate(alphabet)}
    for seed in seeds:assert read(lookup,root,seed['word']) is not None
    if saved['return_failure'] is not None:
        failure=saved['return_failure'];name=failure['panel'];s=failure['s'];t=failure['t']
        assert 0<=s<t<len(plain[name]) and rawfull[name][s+1]!=rawfull[name][t+1]
        word=[ids[c] for c in plain[name][s+1:t+1]]
        assert word==failure['word'] and failure['source_interval']==[s+1,t+1]
        assert failure['full_raw_endpoints']==[s+1,t+1]
        path=read(lookup,root,word);assert path is not None
        assert [canonical[v] for v in failure['path']]==path
    else:
        for name,text in plain.items():
            for s in range(len(text)):
                for t in range(s+1,len(text)):
                    word=[ids[c] for c in text[s+1:t+1]];closed=read(lookup,root,word) is not None
                    if rawfull[name][s+1]==rawfull[name][t+1]:assert closed
                    else:assert not closed
    head=saved['distinct_head_failure']
    if head:
        assert head['a']!=head['b'] and head['word']==[-head['a'],head['b']]
        expected=read(lookup,root,head['word']);assert expected is not None
        assert [canonical[v] for v in head['path']]==expected
    else:
        for a,b in itertools.combinations(range(1,len(alphabet)+1),2):assert read(lookup,root,[-a,b]) is None
    status='REJECT_ORDINARY_ASSIGNMENT' if saved['return_failure'] else ('REJECT_DISTINCT_HEAD_ASSIGNMENT' if head else 'NO_FORCED_CONTRADICTION')
    assert saved['status']==status
    return dict(status=status,initial_vertices=len(canonical),folded_vertices=len(set(canonical)),merges=len(saved['graph']['merges'])),edges,canonical

def tiny_fold(words):
    edges,n=edges_for(words);color=list(range(n))
    while True:
        seen={};change=None
        for a,l,b in edges:
            key=color[a],l
            if key in seen and color[b]!=seen[key]:change=(color[b],seen[key]);break
            seen[key]=color[b]
        if change is None:return seen,color[0]
        a,b=change;color=[b if x==a else x for x in color]
def physical(word,gs):
    pos=0
    for label in word:
        g=gs[abs(label)-1];pos=g.index(pos) if label>0 else g[pos]
    return pos
count=0
queries=[word for size in range(1,5) for word in itertools.product([1,2,-1,-2],repeat=size)]
for n in [3,4]:
    for gs in itertools.product(list(itertools.permutations(range(n))),repeat=2):
        words=[word for size in range(1,4) for word in itertools.product([1,2],repeat=size) if physical(word,gs)==0]
        adj,root=tiny_fold(words)
        for word in words:assert read(adj,root,word) is not None
        for word in queries:
            if read(adj,root,word) is not None:assert physical(word,gs)==0
        count+=1
assert count==r['tiny_known_actions']==612
adj,root=tiny_fold([[1,2],[3,4]])
assert read(adj,root,[1,2,3,4]) is not None and read(adj,root,[-4,-3,-2,-1]) is not None
adj,root=tiny_fold([[1,2]]);assert read(adj,root,[2,1]) is None
adj,root=tiny_fold([[1,2],[1,3]]);assert read(adj,root,[-2,3]) is not None
cal=prior['calibration'];plain={n:cal['pool']['plant_'+n] for n in cal['raw']}
cal_summary,edges,canonical=inspect(plain,{n:[82]+row for n,row in cal['raw'].items()},r['calibration'])
known=json.loads((R/'experiments/source_word_traces/result.json').read_text())['calibration']['permutations']
gs=[known[c] for c in r['calibration']['alphabet']]
assert len({g[0] for g in gs})==len(gs)
points=[None]*r['calibration']['graph']['initial_vertices'];points[0]=0
for a,l,b in edges[::2]:
    assert points[a] is not None
    value=gs[l-1].index(points[a])
    if points[b] is None:points[b]=value
    else:assert points[b]==value
assert points==r['calibration']['known_point_map']
for a,l,b in edges:
    g=gs[abs(l)-1];assert points[b]==(g.index(points[a]) if l>0 else g[points[a]])
point_by_class={}
for i,c in enumerate(canonical):
    if c in point_by_class:assert point_by_class[c]==points[i]
    point_by_class[c]=points[i]
summary=[]
for saved,old in zip(r['cases'],prior['cases']):
    assert (saved['profile'],saved['name'])==(old['profile'],old['name'])
    raw=full if saved['name']=='actual' else control;plain=old['result']['passages']
    item,_,_=inspect(plain,raw,saved['result']);item.update(profile=saved['profile'],name=saved['name']);summary.append(item)
    for q in saved['renames']:
        assert sorted(q)==list(range(83))
        changed={n:[q[v] for v in row] for n,row in raw.items()}
        assert seeds_from(plain,changed)==seeds_from(plain,raw)
        for n,row in raw.items():
            assert all((changed[n][i]==changed[n][j])==(row[i]==row[j]) for i in range(1,len(row)) for j in range(i+1,len(row)))
    print(item,flush=True)
keys=json.dumps([gs,cal['initials']],sort_keys=True,separators=(',',':')).encode()
receipt=dict(status='PASS',summary=summary,calibration=cal_summary,tiny_known_actions=count,
             known_fixture_key_sha256=hashlib.sha256(keys).hexdigest(),result_sha256=sha(P/'result.json'),
             checker_sha256=sha(Path(__file__)),execution_note_hashes={n:sha(P/n) for n in ['run.lookup_initial.py','EXECUTION_NOTE.md']},
             limits='Forced fold proofs only. Graph vertices can be further identified in finite actions; no83point completion or original key recovered.')
(P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n')
