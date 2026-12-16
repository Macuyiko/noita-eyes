"""Independent numerical chart decoding and Hall-certificate/source checks."""
import hashlib
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
receipt=json.loads((HERE/'result.json').read_bytes())
for name,value in receipt['hashes'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
names=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
windows=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34),(0,33,1,33,17)]
assert len(full)==9 and sum(map(len,full.values()))==1036


def objhash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def maps(rows):
    result=[]
    for a,s,b,t,n in windows:
        pairs=[(rows[a][i],rows[b][j]) for i,j in zip(range(s+1,s+n),range(t+1,t+n))]
        op=dict(pairs);assert all(op[x]==y for x,y in pairs) and len(set(op.values()))==len(op)
        result.append(op)
    return result


def decode_pair(rank,order):
    if order=='lex':
        a=next(a for a in range(12) if a*(25-a)//2<=rank<(a+1)*(24-a)//2)
        return a,a+1+rank-a*(25-a)//2
    b=max(b for b in range(1,13) if b*(b-1)//2<=rank)
    return rank-b*(b-1)//2,b


def pairs_for(aux,order):
    return {x:decode_pair(i,order) for i,x in enumerate(sorted(set(range(83))-set(aux)))}


def check_hall(edges,n,answer):
    if answer['status']=='PERMUTATION':
        p=answer['permutation'];assert sorted(p)==list(range(n))
        assert all({p[a],p[b]}==set(target) for (a,b),target in edges)
    else:
        assert answer['status']=='HALL_DEFICIT'
        left=answer.get('vertices');right=answer.get('images')
        assert len(set(left))==len(left) and len(set(right))==len(right)
        neighbors=set()
        for v in left:
            possible={w for w in range(n) if all(w in target for source,target in edges if v in source)}
            neighbors |= possible
        assert neighbors==set(right) and len(right)<len(left)


def all_auxiliary(operations):
    graph={x:set() for x in range(83)}
    for op in operations:
        for x,y in op.items():
            graph[x].add(y);graph[y].add(x)
    allowable=set();pending=set(graph)
    while pending:
        seen={min(pending)};todo=list(seen)
        while todo:
            x=todo.pop()
            for y in graph[x]-seen:
                seen.add(y);todo.append(y)
        pending-=seen
        if len(seen)<=5:
            allowable |= seen
    return [list(aux) for aux in itertools.combinations(sorted(allowable),5)
            if all((x in aux)==(y in aux) for op in operations for x,y in op.items())]


def check_dataset(rows,result):
    ops=maps(rows);auxiliary=all_auxiliary(ops)
    assert auxiliary==result['auxiliary_sets']
    assert len(result['records'])==2*len(auxiliary)
    expected={(tuple(a),order) for a in auxiliary for order in ('lex','colex')}
    seen=set();survivors={(tuple(w['auxiliary']),w['order']):w for w in result['survivors']}
    for record in result['records']:
        key=(tuple(record['auxiliary']),record['order'])
        assert key in expected and key not in seen;seen.add(key)
        chart=pairs_for(*key)
        assert all((x in chart)==(y in chart) for op in ops for x,y in op.items())
        if record.get('survived'):
            witness=survivors[key];assert len(witness['maps'])==4
            for op,answer in zip(ops,witness['maps']):
                edges=[(chart[x],chart[y]) for x,y in op.items() if x in chart]
                check_hall(edges,13,answer)
        else:
            op=ops[record['failed_map']]
            edges=[(chart[x],chart[y]) for x,y in op.items() if x in chart]
            check_hall(edges,13,record['proof'])
    assert seen==expected
    assert result['status']==('VISIBLE_EMBEDDINGS' if survivors else 'ALL_REJECTED')
    return len(seen)


tiny_keys=0
for case in receipt['tiny']:
    edges=case['edges'];count=0
    for p in itertools.permutations(range(4)):
        count+=all({p[a],p[b]}==set(target) for (a,b),target in edges);tiny_keys+=1
    assert count==case['oracle_count']
    check_hall(edges,4,case['answer'])
assert tiny_keys==768

source_moves=0;control_charts=0
for control in receipt['controls']:
    source=control['source'];seed=source['seed'];order=source['order']
    rng=random.Random(seed);aux=sorted(rng.sample(range(83),5));initial=rng.sample(range(13),13)
    positions=[(p,t) for p,name in enumerate(names) for t in range(len(full[name]))]
    graph={x:set() for x in positions}
    for a,s,b,t,n in windows:
        for i in range(1,n):
            x=(a,s+i);y=(b,t+i);graph[x].add(y);graph[y].add(x)
    groups=[];pending=set(positions)
    while pending:
        seen={min(pending)};todo=list(seen)
        while todo:
            x=todo.pop()
            for y in graph[x]-seen:
                seen.add(y);todo.append(y)
        groups.append(seen);pending-=seen
    col={x:i for i,g in enumerate(groups) for x in g};values={}
    for x in positions:
        values[col[x]]=rng.randrange(71)
    heads=[(i,j) for i in range(1,13) for j in range(i+1,13)]
    eyes=sorted(set(range(83))-set(aux));rows=[];inputs=[]
    for p,name in enumerate(names):
        where={c:i for i,c in enumerate(initial)};row=[];codes=[]
        for t in range(len(full[name])):
            code=values[col[p,t]];codes.append(code)
            if code>=66:
                row.append(aux[code-66])
            else:
                i,j=heads[code];c0=next(c for c,v in where.items() if v==0)
                ci=next(c for c,v in where.items() if v==i);cj=next(c for c,v in where.items() if v==j)
                a,b=sorted((ci,cj));rank=a*(25-a)//2+b-a-1 if order=='lex' else b*(b-1)//2+a
                row.append(eyes[rank]);where[ci]=0;where[cj]=i;where[c0]=j
            source_moves+=1
        rows.append(row);inputs.append(codes)
    assert rows==source['rows'] and aux==source['auxiliary']
    assert objhash(rows)==source['source_sha256'] and objhash(inputs)==source['input_sha256']
    assert objhash(dict(initial=initial,auxiliary=aux,order=order))==source['key_sha256']
    control_charts+=check_dataset(rows,control['result'])
    assert len(control['result']['survivors'])==1
    witness=control['result']['survivors'][0]
    assert witness['auxiliary']==aux and witness['order']==order
target_charts=check_dataset([full[p] for p in names],receipt['target'])
assert receipt['target']['status']=='ALL_REJECTED' and target_charts==3146

# Reversing numerical eye order changes lex to colex up to vertex reversal.
for r in range(78):
    a,b=decode_pair(77-r,'lex')
    assert tuple(sorted((12-a,12-b)))==decode_pair(r,'colex')
out=dict(status='PASS',tiny_vertex_permutations=tiny_keys,source_moves=source_moves,
         control_charts_checked=control_charts,target_charts_checked=target_charts,
         hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (HERE/'result.json',Path(__file__))})
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print('PASS:',target_charts,'target chart Hall proofs;',control_charts,'control charts;',source_moves,'source moves;',tiny_keys,'tiny vertex maps')
