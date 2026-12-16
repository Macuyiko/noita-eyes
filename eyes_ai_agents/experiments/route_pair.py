from route_span import C,D,Path,json,hashlib,itertools
P=Path(__file__)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
F=P.with_name('route_split.json');A=P.with_name('route_audit.json')
split=json.loads(F.read_bytes());audit=json.loads(A.read_bytes())
assert {tuple(e['mask']) for e in split['results']}=={m for m in itertools.product(range(2),repeat=3) if not m[0]*m[2]}
assert all(e['result']['status']=='False' for e in split['results'])
for name,digest in split['hashes'].items():
    f=P.with_name(name)
    if name==C.name:f=C
    elif not f.exists():f=P.parent/'faro_mirrors'/name
    assert sha(f)==digest
def links(d,start):
    # label x starts in slot r. On each tick a card may take either branch independently.
    choices=[{(i-1)%83,((d-i if i in (0,d) else i)-1)%83} for i in range(83)]
    reach=[{r} for r in range(83)];seen={}
    for t in range(start,79):
        if t in (26,27,28,29,44,48,74,78):seen[t]=reach
        reach=[set().union(*(choices[x] for x in row)) for row in reach]
    out=[]
    for k,i,l,j in [('W3',26,'E3',27),('W3',28,'E3',29),('W1',44,'W1',74),('W1',48,'W1',78)]:
        assert (D[k][i],D[l][j])==(19,13)
        out.append({(r,q) for r,a in enumerate(seen[i]) for q,b in enumerate(seen[j]) if r!=q and a&b})
    return [[len(x&y) for y in out[2:]] for x in out[:2]]
results={}
for start in (0,1):
    unsolved=set(audit['report'][str(start)]['unknown'])-{1}
    assert unsolved==set(range(2,10))
    results[start]={d:links(d,start) for d in sorted(unsolved)}
    print(start,results[start])
P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:sha(f)for f in [C,P,F,A]},coordinates='raw start 0/1 to end; row W3 at 26,28 col W1 at 44,48',results=results))+'\n')
