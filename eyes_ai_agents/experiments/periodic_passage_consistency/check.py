"""BFS components and source-path audit, independent of runner's union-find."""
import hashlib,importlib.util,itertools,json
from collections import defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads((P/'result.json').read_text()); cp=R/'data/corpus.json'
assert sha(cp.read_bytes())==r['corpus_sha256']
assert sha((P/'run.py').read_bytes())==r['code_sha256']
assert sha((P/'PLAN.md').read_bytes())==r['plan_sha256']
rows=json.loads(cp.read_text())['full'];assert sum(map(len,rows.values()))==1036
windows=[['H1','E2',39,'E2',74,32],['H2','E4',57,'E5',58,33],['H3','E4',68,'W4',71,34],['H4','E4',68,'E5',69,30],['W1shift30','W1',33,'W1',63,33]]
assert r['windows']==windows

def audit(data,d,ws,result):
    graph=defaultdict(set);source_edges=set()
    for label,a,x,b,y,n in ws:
        for k in range(n):
            u=((x+k)%d,data[a][x+k]);v=((y+k)%d,data[b][y+k])
            graph[u].add(v);graph[v].add(u)
            source_edges.add((label,a,x+k,b,y+k,u,v))
    unseen=set(graph);components=[]
    while unseen:
        todo=[min(unseen)];reached=set(todo)
        while todo:
            at=todo.pop()
            for nxt in graph[at]-reached:reached.add(nxt);todo.append(nxt)
        unseen-=reached;components.append(sorted(reached))
    conflicts=[group for group in components if len({p for p,c in group})<len(group)]
    okay=not conflicts
    assert okay==(result['status']=='PARTIAL_DECODER_COMPATIBLE')
    if okay:
        assert result['input_alphabet_upper_bound']==len(components)
        assert sorted(components)==sorted([list(map(tuple,g)) for g in result['classes']])
    else:
        path=result['path'];assert path
        first=tuple(path[0]['source']);last=tuple(path[-1]['target'])
        assert first[0]==last[0]==result['same_phase'] and first[1]!=last[1]
        assert [first[1],last[1]]==result['symbols']
        current=first
        for step in path:
            u,v=tuple(step['source']),tuple(step['target']);eq=step['equation']
            assert u==current and v in graph[u]
            a,x=eq['left'];b,y=eq['right'];key=(eq['window'],a,x,b,y)
            assert (*key,u,v) in source_edges or (*key,v,u) in source_edges
            current=v
    return okay

def suite(data,tests):
    assert [x['period'] for x in tests]==list(range(1,17))
    for x in tests:
        audit(data,x['period'],windows[:3],x['primary'])
        audit(data,x['period'],windows,x['all_five'])

# Directly exercise the production gate on all 64 tiny edge graphs. The initial
# runner's pre-target toy tested the UF logic separately; this direct gate audit
# is post-target and does not change its equations, parameters, or results.
spec=importlib.util.spec_from_file_location('periodic_gate',P/'run.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
nodes=list(itertools.product(range(2),repeat=2));possible=list(itertools.combinations(range(4),2))
for mask in range(64):
    selected=[e for i,e in enumerate(possible) if mask>>i&1]
    tiny={};ws=[]
    for k,(a,b) in enumerate(selected):
        an,bn=f'a{k}',f'b{k}';u,v=nodes[a],nodes[b]
        tiny[an]=[0,0];tiny[bn]=[0,0];tiny[an][u[0]]=u[1];tiny[bn][v[0]]=v[1]
        ws.append((str(k),an,u[0],bn,v[0],1))
    expected=any(c[0]!=c[1] and c[2]!=c[3] and all(c[a]==c[b] for a,b in selected) for c in itertools.product(range(4),repeat=4))
    assert (module.gate(tiny,2,ws)['status']=='PARTIAL_DECODER_COMPATIBLE')==expected

assert len(r['plants'])==18
for plant in r['plants']:
    d=plant['period'];size=plant['input_alphabet'];assert size in [37,63,83]
    plain,codes,key=plant['plaintext'],plant['ciphertext'],plant['key']
    assert {n:len(v) for n,v in codes.items()}=={n:len(v) for n,v in rows.items()}
    assert len(key)==d and all(sorted(k)==list(range(83)) for k in key)
    for name in rows:
        assert all(0<=p<size for p in plain[name])
        assert codes[name]==[key[i%d][p] for i,p in enumerate(plain[name])]
    for _,a,x,b,y,n in windows:assert plain[a][x:x+n]==plain[b][y:y+n]
    suite(codes,plant['tests']);assert plant['tests'][d-1]['all_five']['status']=='PARTIAL_DECODER_COMPATIBLE'
suite(rows,r['actual'])
perm=r['renaming'];assert sorted(perm)==list(range(83))
suite({n:[perm[c] for c in v] for n,v in rows.items()},r['renamed'])
for a,b in zip(r['actual'],r['renamed'],strict=True):
    for k in ['primary','all_five']:assert a[k]['status']==b[k]['status']
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode('utf-8')
plant_hashes=[dict(period=p['period'],input_alphabet=p['input_alphabet'],seed=p['seed'],plaintext_sha256=sha(canonical(p['plaintext'])),key_sha256=sha(canonical(p['key'])),ciphertext_sha256=sha(canonical(p['ciphertext']))) for p in r['plants']]
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__).read_bytes()),result_sha256=sha((P/'result.json').read_bytes()),dependencies={str(p):sha(p.read_bytes()) for p in [cp,P/'run.py',P/'PLAN.md']},direct_gate_tiny_oracles=64,full_shaped_positive_plants=18,plant_hash_encoding='UTF-8 json.dumps(sort_keys=True,separators=(comma,colon)), no newline',plant_hashes=plant_hashes,periods=16,partial_constraint_survivors=[x['period'] for x in r['actual'] if x['all_five']['status']=='PARTIAL_DECODER_COMPATIBLE'])
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k not in ['dependencies','plant_hashes']}))
