import collections,hashlib,itertools,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();NAMES=['E1','W1','E2']
r=json.loads((P/'result.json').read_text(encoding='utf-8'))
deps=[R/'data/corpus.json',P/'run.py',P/'PLAN.md',P.parent/'source_prefix_tree/result.json']
for field,p in zip(['corpus_sha256','code_sha256','plan_sha256','prior_sha256'],deps):assert r[field]==sha(p)
c=json.loads(deps[0].read_text())['full'];assert sum(map(len,c.values()))==1036
def failure(a,b):
    pa={};pb={}
    for j in range(min(len(a),len(b))):
        if pa.get(a[j],-1)!=pb.get(b[j],-1):return j
        pa[a[j]]=j;pb[b[j]]=j
    return None
def rules(raw):
    output={}
    for ai,a in enumerate(NAMES):
        for b in NAMES[ai:]:
            items=[]
            for i in range(1,len(raw[a])):
                for j in range(1,len(raw[b])):
                    if a==b and i>=j:continue
                    k=failure(raw[a][i-1:],raw[b][j-1:])
                    if k is not None:items.append([i,j,k])
            output[a+'/'+b]=sorted(items,key=lambda t:(t[2],t[0],t[1]))
    return output
def conflict(text,p,q,conditions):
    for i,j,k in conditions:
        if all(text[p+i+offset]==text[q+j+offset] for offset in range(k)):return [i,j,k]
    return None
def inspect(text,prefixes,raw,conditions,saved):
    assert not saved['limited']
    selfcases={n:{} for n in NAMES};expected=[];cartesian=0;groups=[]
    for prefix in prefixes:
        starts=[m.start() for m in re.finditer('(?='+re.escape(prefix)+')',text)]
        domains={n:[p for p in starts if p+len(raw[n])<=len(text)] for n in NAMES}
        for n in NAMES:
            for p in domains[n]:selfcases[n][str(p)]=conflict(text,p,p,conditions[n+'/'+n])
        kept={n:[p for p in domains[n] if selfcases[n][str(p)] is None] for n in NAMES}
        eligible=0;surviving=0
        for triple in itertools.product(*(kept[n] for n in NAMES)):
            cartesian+=1
            if len(set(text[p+24] for p in triple))!=3:continue
            eligible+=1
            if all(conflict(text,triple[i],triple[j],conditions[NAMES[i]+'/'+NAMES[j]]) is None for i,j in [(0,1),(0,2),(1,2)]):
                expected.append(dict(prefix=prefix,starts=dict(zip(NAMES,triple))));surviving+=1
        groups.append(dict(prefix=prefix,domains=domains,kept=kept,eligible_triples=eligible,survivors=surviving))
    assert selfcases==saved['selfcases'] and groups==saved['groups']
    assert expected==saved['survivors'] and cartesian==saved['cartesian_considered']
    for key,answer in saved['paircases'].items():
        left,right=key.split('/');a,pa=left.split(':');b,pb=right.split(':')
        assert conflict(text,int(pa),int(pb),conditions[a+'/'+b])==answer
    return len(expected)
cal=r['calibration'];assert sorted(cal['initial'])==list(range(83))
assert len({p[0] for p in cal['permutations'].values()})==26
for perm in cal['permutations'].values():assert sorted(perm)==list(range(83)) and perm[0]!=0
for n,plain in cal['plain'].items():
    cards=cal['initial'][:];emitted=[]
    # Explicit card destinations rather than producer indexing comprehension.
    for char in plain:
        permutation=cal['permutations'][char];new=[None]*83
        for destination,source in enumerate(permutation):new[destination]=cards[source]
        cards=new;emitted.append(cards[0])
    assert emitted==cal['raw'][n]
assert cal['source']=='zz'.join(cal['plain'].values())
cr=rules(cal['raw']);assert cr==cal['rules']
assert inspect(cal['source'],['abcdefghijklmnopqrstuvwx'],cal['raw'],cr,cal['result'])>=1
assert any(s['starts']==cal['truth'] for s in cal['result']['survivors'])
assert failure([1,0,1,0],[0,1,0]) is None and failure([1,0,1,2],[0,1,2])==2
raw={n:c[n][1:] for n in NAMES};conditions=rules(raw);assert conditions==r['rules']
prior=json.loads(deps[3].read_text(encoding='utf-8'));summary={}
for mode,case in r['sources'].items():
    path=R/r['normalized'][mode]['path'];assert sha(path)==r['normalized'][mode]['sha256'];deps.append(path)
    text=path.read_text(encoding='utf-8');prefixes=[p['prefix'] for p in prior['sources'][mode]['p24']]
    # Independent completeness check of the inherited P24 prefix universe.
    buckets=collections.defaultdict(list)
    for p in range(len(text)-min(map(len,raw.values()))+1):buckets[text[p:p+24]].append(p)
    qualified=set()
    for prefix,positions in buckets.items():
        if len(positions)<3:continue
        neighbours={n:{text[p+24] for p in positions if p+len(raw[n])<=len(text)} for n in NAMES}
        if all(len(set().union(*(neighbours[n] for n in subset)))>=size for size in [1,2,3] for subset in itertools.combinations(NAMES,size)):qualified.add(prefix)
    assert qualified==set(prefixes);del buckets
    summary[mode]=dict(surviving_triples=inspect(text,prefixes,raw,conditions,case),limited=False)
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__)),result_sha256=sha(P/'result.json'),dependencies={str(p.relative_to(R)):sha(p) for p in deps},summary=summary)
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
