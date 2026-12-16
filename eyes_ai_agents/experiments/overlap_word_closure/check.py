import collections,hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text())
deps=[R/'data/corpus.json',R/'data/relations.json',P/'run.py',P/'PLAN.md']
for field,p in zip(['corpus_sha256','relations_sha256','code_sha256','plan_sha256'],deps):assert r[field]==sha(p)
def first_bad(a,b):
    pa={};pb={}
    for k in range(min(len(a),len(b))):
        if pa.get(a[k],-1)!=pb.get(b[k],-1):return k
        pa[a[k]]=k;pb[b[k]]=k
    return None
def evaluate(c,relations,mask):
    nodes=[(n,i) for n,a in c.items() for i in range(len(a))];edges=collections.defaultdict(set)
    for bit,(na,sa,nb,sb,length) in enumerate(relations):
        if mask>>bit&1:
            for k in range(1,length):a=(na,sa+k);b=(nb,sb+k);edges[a].add(b);edges[b].add(a)
    label={};index=0
    for node in nodes:
        if node in label:continue
        stack=[node];label[node]=index
        while stack:
            a=stack.pop()
            for b in edges[a]:
                if b not in label:label[b]=index;stack.append(b)
        index+=1
    groups=collections.defaultdict(list)
    for node in nodes:groups[label[node]].append(node)
    failures=[];pairs=0
    for group in groups.values():
        for (na,a),(nb,b) in itertools.combinations(group,2):
            maximum=min(len(c[na])-a,len(c[nb])-b)
            length=next((k for k in range(maximum) if label[na,a+k]!=label[nb,b+k]),maximum)
            pairs+=1;k=first_bad(c[na][a-1:a+length],c[nb][b-1:b+length])
            if k is not None:failures.append(dict(starts=[[na,a],[nb,b]],forced_word_length=length,first_bad_word_length=k,raw_windows=[[na,a-1,a+k],[nb,b-1,b+k]],traces=[c[na][a-1:a+k],c[nb][b-1:b+k]]))
    return dict(mask=mask,forced_start_pairs=pairs,failures=failures,status='INCONSISTENT' if failures else 'UNKNOWN')
cal=r['calibration'];local=cal['local_relations'];assert local==[['A',0,'B',0,33],['A',11,'B',11,30]]
for plant in cal['plants']:
    for perm in plant['permutations']:assert sorted(perm)==list(range(83))
    inverse=[]
    for perm in plant['permutations']:
        inv=[None]*83
        for dest,oldpos in enumerate(perm):inv[oldpos]=dest
        inverse.append(inv)
    output={}
    for name,deck in zip(['A','B'],plant['initial']):
        assert sorted(deck)==list(range(83));positions={card:p for p,card in enumerate(deck)};out=[deck[0]]
        for op in plant['word']:
            positions={card:inverse[op][p] for card,p in positions.items()};out.append(next(card for card,p in positions.items() if p==0))
        output[name]=out
    assert output==plant['raw']
    assert [evaluate(output,local,m) for m in range(4)]==plant['records'] and all(not x['failures'] for x in plant['records'])
assert [evaluate(cal['negative_raw'],local,m) for m in range(4)]==cal['negative']
assert not cal['negative'][1]['failures'] and not cal['negative'][2]['failures'] and cal['negative'][3]['failures']
c=json.loads(deps[0].read_text())['full'];assert sum(map(len,c.values()))==1036
rel=r['relations'];assert rel==[['E2',39,'E2',74,32],['E4',57,'E5',58,33],['E4',68,'E5',69,30],['E4',68,'W4',71,34]]
registered=json.loads(deps[1].read_text())['windows']
assert all(x in registered for x in rel)
for na,a,nb,b,length in registered:
    assert first_bad(c[na][a:a+length],c[nb][b:b+length]) is None
    assert any(n==na and m==nb and a-s==b-t and s<=a and a+length<=s+size for n,s,m,t,size in rel)
actual=[evaluate(c,rel,m) for m in range(16)];assert actual==r['actual']
bad={x['mask'] for x in actual if x['failures']};minimal=sorted(m for m in bad if not any(other!=m and other&m==other for other in bad));assert minimal==r['minimal_inconsistent']
renamed={n:[(17*v+9)%83 for v in a] for n,a in c.items()}
assert [evaluate(renamed,rel,m)['status'] for m in range(16)]==r['control_statuses']==[x['status'] for x in actual]
assert c['E4'][67]==c['E4'][90]==26 and c['E5'][68]==54 and c['E5'][91]==73
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__)),result_sha256=sha(P/'result.json'),dependencies={str(p.relative_to(R)):sha(p) for p in deps},minimal_inconsistent=minimal,inconsistent_masks=sorted(bad),singleton_masks=[m for m in [1,2,4,8] if m not in bad])
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
