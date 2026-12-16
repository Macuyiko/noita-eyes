"""Separate formula/domain/source replay; never imports producer."""
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
r=json.loads((HERE/'result.json').read_bytes())
assert r['parameter']==[83,33,8,41]
words=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33)]
assert r['words_raw']==list(map(list,words))
for path,h in r['hashes'].items():
    assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h

# Closed-form branches, independently compared with saved transition preflight.
for entry in r['preflight']:
    p,d,s,k=entry['param']; found=[]
    for a,b,c in itertools.product(range(k),repeat=3):
        expected=((b==(a+s)%p and c==(a+2*s)%p) or
                  (b!=(a+s)%p and c==(a+d+2*s)%p))
        deck=list(range(p)); outputs=[]
        for h in (a,b,c):
            outputs.append(deck[h]); j=(h+d)%p
            deck[h],deck[j]=deck[j],deck[h]
            deck=[deck[(i-s)%p] for i in range(p)]
        assert expected==(outputs[0]==outputs[2] and outputs[0]!=outputs[1])
        if expected: found.append([a,b,c])
    assert entry['words']==k**3 and entry['aba']==len(found)
    if p==83: assert found==r['relation']

corpus=json.loads((ROOT/'data/corpus.json').read_bytes())
raw=[corpus['full'][n] for n in corpus['names']]
old=json.loads((ROOT/'experiments/naugam_eager_cnf/source.json').read_bytes())
fresh=json.loads((HERE/'fresh.json').read_bytes())
physical=0
for source in (old,fresh):
    assert sorted(source['key'])==list(range(83))
    for observed,heads in zip(source['rows'],source['inputs']):
        pos={card:i for i,card in enumerate(source['key'])}
        for symbol,h in zip(observed,heads):
            assert pos[symbol]==h
            partner=(h+33)%83
            pos={card:((partner if x==h else h if x==partner else x)+8)%83
                 for card,x in pos.items()}
            physical+=1
        assert len(observed)==len(heads)

def audit(rows,result,known=None):
    off=result['offset']; policy=result['policy']
    # Independently form an undirected graph of head-equality hypotheses.
    prefixes={}; paths=[]; edges={}
    for row in rows:
        path=[]
        for j in range(len(row)):
            key=tuple(row[:j+1])
            if key not in prefixes: prefixes[key]=len(prefixes)
            path.append(prefixes[key])
        paths.append(path)
    edges={v:set() for v in prefixes.values()}
    if policy:
        for a,u,b,v,n in words:
            for j in range(n):
                x,y=paths[a][u-off+j],paths[b][v-off+j]
                edges[x].add(y); edges[y].add(x)
    classes={}
    for v in edges:
        if v in classes: continue
        todo=[v]; component=set()
        while todo:
            q=todo.pop()
            if q in component: continue
            component.add(q); todo.extend(edges[q]-component)
        for q in component: classes[q]=min(component)
    paths=[[classes[v] for v in path] for path in paths]
    observations=[]
    for n,row in enumerate(rows):
        for j in range(len(row)-2):
            if row[j]==row[j+2] and row[j]!=row[j+1]:
                observations.append(dict(panel=n,raw_start=j+off,
                    outputs=row[j:j+3],variables=paths[n][j:j+3]))
    assert observations==result['aba']
    domains={v:set(range(41)) for v in classes.values()}
    changed=True
    while changed:
        changed=False
        for obs in observations:
            a,b,c=obs['variables']; ids=sorted({a,b,c})
            supported={v:set() for v in ids}
            for values in itertools.product(*(domains[v] for v in ids)):
                assign=dict(zip(ids,values)); x,y,z=assign[a],assign[b],assign[c]
                if (y==(x+8)%83 and z==(x+16)%83) or (y!=(x+8)%83 and z==(x+49)%83):
                    for v in ids: supported[v].add(assign[v])
            for v in ids:
                if domains[v]!=supported[v]: domains[v]=supported[v]; changed=True
    assert len(domains)==result['classes']
    assert sum(map(len,domains.values()))==result['final_mass']
    assert 41*len(domains)==result['initial_mass']
    assert result['restricted']=={str(v):sorted(x) for v,x in domains.items() if len(x)!=41}
    assert result['empty']==sum(not x for x in domains.values())
    if known is not None:
        for path,inputs in zip(paths,known):
            for v,h in zip(path,inputs): assert h in domains[v]

for i,source in enumerate((old,fresh)):
    for j in range(2): audit(source['rows'],r['controls'][2*i+j],source['inputs'])
for result in r['target']:
    audit([row[result['offset']:] for row in raw],result)
out=dict(status='PASS',literal_head_words=sum(x['words'] for x in r['preflight']),
         physical_source_cells=physical,domain_closures=8,
         result_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest())
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(out)
