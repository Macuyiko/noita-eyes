from pathlib import Path
import hashlib,itertools,json

P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text(encoding='utf-8'))
for name,digest in r['hashes'].items():assert sha(R/name)==digest
full=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,full.values()))==1036
prior=json.loads((R/'experiments/book_arbitrary_iv/result.json').read_text(encoding='utf-8'))
old=json.loads((R/'experiments/return_word_folding/result.json').read_text(encoding='utf-8'))
ci=json.loads((R/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(full,next(c['full'] for c in ci['cases'] if c['name']=='control')))

def rebuild(plain,raw):
    alphabet=sorted(set(''.join(plain.values())));code={c:i+1 for i,c in enumerate(alphabet)}
    vertices={():0};words=[()];edges=[];ends={};equal=[]
    for name,text in plain.items():
        assert len(text)==len(raw[name]);ends[name]=[0]
        for t in range(1,len(text)):
            w=tuple(-code[c] for c in text[1:t+1][::-1])
            for end in range(1,len(w)+1):
                prefix=w[:end]
                if prefix not in vertices:
                    v=len(words);vertices[prefix]=v;words.append(prefix)
                    a=vertices[prefix[:-1]];l=prefix[-1];edges.extend([(a,l,v),(v,-l,a)])
            ends[name].append(vertices[w])
        previous={}
        for t,value in enumerate(raw[name]):
            if value in previous:equal.append([name,previous[value],t])
            previous[value]=t
    return alphabet,words,edges,ends,equal

def inspect(plain,raw,saved):
    assert saved['status']!='UNKNOWN_RESOURCE'
    alphabet,words,edges,ends,equal=rebuild(plain,raw)
    assert alphabet==saved['alphabet'] and len(words)==saved['initial_vertices']
    assert ends==saved['ends'] and equal==saved['equalities']
    parent=list(range(len(words)))
    def find(x):
        while parent[x]!=x:x=parent[x]
        return x
    def join(a,b):
        a,b=find(a),find(b);parent[max(a,b)]=min(a,b)
    for n,s,t in equal:assert raw[n][s]==raw[n][t];join(ends[n][s],ends[n][t])
    g=saved['graph']
    for e1,e2 in g['merges']:
        a,l,b=edges[e1];c,k,d=edges[e2]
        assert l==k and find(a)==find(c) and find(b)!=find(d);join(b,d)
    roots=g['roots'];assert len(roots)==len(words)
    assert all(find(i)==find(root) for i,root in enumerate(roots))
    assert len({find(i) for i in range(len(words))})==len(set(roots))
    expected={}
    for a,l,b in edges:
        key=roots[a],l
        assert key not in expected or expected[key]==roots[b];expected[key]=roots[b]
    adj={(a,l):b for a,l,b in g['edges']};assert adj==expected
    expected_bases=set()
    for n,row in raw.items():
        for s in range(len(row)):
            for t in range(s+1,len(row)):
                if row[s]!=row[t]:
                    a,b=roots[ends[n][s]],roots[ends[n][t]];assert a!=b
                    expected_bases.add(tuple(sorted((a,b))))
    proven=set();bases=set();proofs=saved['inequalities']['proofs']
    for i,proof in enumerate(proofs):
        a,b=proof['pair'];assert a<b and (a,b) not in proven
        if 'base' in proof:
            n,s,t=proof['base'];assert raw[n][s]!=raw[n][t]
            assert (a,b)==tuple(sorted((roots[ends[n][s]],roots[ends[n][t]])));bases.add((a,b))
        else:
            at=proof['parent'];label=proof['label'];assert 0<=at<i
            x,y=proofs[at]['pair'];assert (x,label) in adj and (y,label) in adj
            assert (a,b)==tuple(sorted((adj[x,label],adj[y,label])))
        proven.add((a,b))
    assert bases==expected_bases and len(proofs)<=500000
    assert saved['inequalities']['expanded']<=len(proofs)
    if not saved['inequalities']['limited']:
        signed={}
        for a,l,b in g['edges']:signed.setdefault(a,{})[l]=b
        for a,b in proven:
            for l in signed.get(a,{}).keys()&signed.get(b,{}).keys():assert tuple(sorted((signed[a][l],signed[b][l]))) in proven
    clique=saved['clique'];vertices=clique['vertices'];assert len(set(vertices))==clique['size']==len(vertices)
    assert all(tuple(sorted(pair)) in proven for pair in itertools.combinations(vertices,2))
    assert clique['starts']<=128
    assert saved['status']==('REJECT_DEGREE83' if len(vertices)>=84 else 'UNKNOWN')
    summary=dict(status=saved['status'],initial_vertices=len(words),folded_vertices=len(set(roots)),
                 proven_inequalities=len(proven),inequality_limited=saved['inequalities']['limited'],
                 certified_clique=len(vertices),largest_panel_distinct=max(len(set(row)) for row in raw.values()))
    return summary,words,roots,proofs

cal=prior['calibration'];plain={n:cal['pool']['plant_'+n] for n in cal['raw']}
summary,words,roots,proofs=inspect(plain,cal['raw'],r['calibration'])
known=json.loads((R/'experiments/source_word_traces/result.json').read_text())['calibration']['permutations']
keyhash=hashlib.sha256(json.dumps([cal['initials'],known],sort_keys=True,separators=(',',':')).encode()).hexdigest()
assert keyhash==cal['key_sha256']
alphabet=r['calibration']['alphabet'];points=[]
for word in words:
    at=0
    for l in word:
        g=known[alphabet[abs(l)-1]];at=g[at] if l<0 else g.index(at)
    points.append(at)
assert points==r['calibration']['known_point_map']
colors={}
for v,color in zip(roots,points):
    if v in colors:assert colors[v]==color
    colors[v]=color
for name,text in plain.items():
    frame=[cal['initials'][name][x] for x in known[text[0]]]
    assert [frame[points[v]] for v in r['calibration']['ends'][name]]==cal['raw'][name]
assert all(colors[a]!=colors[b] for a,b in [p['pair'] for p in proofs]);assert summary['certified_clique']<=83
tiny=0
for n in [3,4]:
    for gs in itertools.product(list(itertools.permutations(range(n))),repeat=2):
        pairs={(0,1)}
        while True:
            update=set(pairs)
            for a,b in pairs:
                for g in gs:
                    update.add(tuple(sorted((g[a],g[b]))));update.add(tuple(sorted((g.index(a),g.index(b)))))
            if update==pairs:break
            pairs=update
        assert all(a!=b for a,b in pairs);tiny+=1
assert tiny==r['tiny_actions']==612
selected=[src for prev,src in zip(old['cases'],prior['cases']) if prev['result']['status']=='NO_FORCED_CONTRADICTION']
assert len(selected)==len(r['cases'])==2
results=[]
for saved,src in zip(r['cases'],selected):
    assert (saved['profile'],saved['name'])==(src['profile'],src['name'])
    raw={n:row[1:] for n,row in (full if src['name']=='actual' else control).items()}
    item,_,_,_=inspect(src['result']['passages'],raw,saved['result']);item.update(profile=src['profile'],name=src['name']);results.append(item);print(item,flush=True)
receipt=dict(status='PASS',summary=results,calibration=summary,tiny_actions=tiny,
             known_fixture_key_sha256=keyhash,
             result_sha256=sha(P/'result.json'),checker_sha256=sha(Path(__file__)),
             limits='All inequality proofs and reported cliques checked; closure capped, clique heuristic not maximum, no83point action proved.')
(P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n')
