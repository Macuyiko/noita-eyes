import collections,hashlib,itertools,json,math
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text())
deps=[R/'data/corpus.json',P.parent/'marker_trail/result.json',P/'run.py',P/'PLAN.md']
for field,p in zip(['corpus_sha256','trail_sha256','code_sha256','plan_sha256'],deps):assert r[field]==sha(p)
c=json.loads(deps[0].read_text())['full'];assert sum(map(len,c.values()))==1036
names=list(c);body={n:a[1:] for n,a in c.items()};lcp={}
for a,b in itertools.combinations(names,2):
    depth=0
    for x,y in zip(body[a],body[b]):
        if x!=y:break
        depth+=1
    lcp[a,b]=depth
clades=collections.defaultdict(list)
for depth in range(1,max(lcp.values())+1):
    remaining=set(names)
    while remaining:
        start=min(remaining);component={start};remaining.remove(start);pending=[start]
        while pending:
            current=pending.pop()
            neighbours=[n for n in remaining if lcp.get((current,n),lcp.get((n,current),0))>=depth]
            for n in neighbours:remaining.remove(n);component.add(n);pending.append(n)
        if 1<len(component)<9:clades[frozenset(component)].append(depth)
assert clades=={frozenset(g['members']):g['depths'] for g in r['clades']}
groups=[set(g['members']) for g in r['clades']]
def failures(order):
    out=[]
    for k,g in enumerate(groups):
        bits=sum(1<<i for i,name in enumerate(order) if name in g)
        if (bits & ~(bits<<1)).bit_count()!=1:out.append(k)
    return out
tr=json.loads(deps[1].read_text())
assert len(r['records'])==len(tr['trails'])==168
for entry,source in zip(r['records'],tr['trails']):
    trail=[names[i] for i in source['order']]
    # Bucket construction rather than stable-sort implementation.
    order=[n for d in range(5) for n in trail if c[n][0]%5==d]
    assert entry==dict(trail=trail,first_column=order,failures=failures(order),observed=source['order']==tr['chosen']['order'])
assert r['chosen']==next(x for x in r['records'] if x['observed'])
assert r['compatible_trails']==sum(not x['failures'] for x in r['records'])
assert r['distinct_orders']==len({tuple(x['first_column']) for x in r['records']})
assert r['distinct_compatible_orders']==len({tuple(x['first_column']) for x in r['records'] if not x['failures']})
assert r['e5_trails']==sum(x['trail'][0]=='E5' for x in r['records'])
assert r['e5_compatible']==sum(x['trail'][0]=='E5' and not x['failures'] for x in r['records'])
hist=collections.Counter(len(failures(order)) for order in itertools.permutations(names))
assert {str(k):v for k,v in hist.items()}==r['arbitrary_failure_histogram']
# Independent tree formula: every node's children may be arbitrarily ordered.
family=[frozenset(names),*clades,*[frozenset([n]) for n in names]]
count=1
for parent in family:
    children=[g for g in family if g<parent and not any(g<h<parent for h in family)]
    count*=math.factorial(len(children))
assert count==hist[0] and sum(hist.values())==math.factorial(9)
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__)),result_sha256=sha(P/'result.json'),dependencies={str(p.relative_to(R)):sha(p) for p in deps},compatible_trails=r['compatible_trails'],e5_compatible=r['e5_compatible'],arbitrary_compatible=count)
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
