"""Independent graph, recency and every-membership certificate verification."""
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
receipt=json.loads((HERE/'result.json').read_bytes())
for name,value in receipt['hashes'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
names=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
assert len(full)==9 and sum(map(len,full.values()))==1036
windows=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34),(0,33,1,33,17)]
total=0;simple=[]
for case in receipt['results']:
    offset=case['payload_raw_offset'];count=case['window_count']
    assert offset in (0,1,2) and count in (3,4)
    rows=[full[p][offset:] for p in names]
    graph={x:set() for x in range(83)};pairs=[]
    for a,s,b,t,n in windows[:count]:
        for i in range(1,n):
            ca=(a,s+i-offset);cb=(b,t+i-offset)
            x=rows[ca[0]][ca[1]];y=rows[cb[0]][cb[1]]
            graph[x].add(y);graph[y].add(x);pairs.append((ca,cb))
    pending=set(range(83));components=[]
    while pending:
        component={min(pending)};queue=list(component)
        while queue:
            x=queue.pop()
            for y in graph[x]-component:
                component.add(y);queue.append(y)
        pending-=component;components.append(sorted(component))
    components.sort(key=lambda g:(-len(g),g))
    assert components==case['components']
    core=set(components[0]);outside=components[1:]
    equations=[]
    for ca,cb in pairs:
        a,i=ca;b,j=cb
        x=rows[a][i];y=rows[b][j]
        if x not in core or y not in core:
            continue
        ua=[k for k in range(i) if rows[a][k]==x]
        ub=[k for k in range(j) if rows[b][k]==y]
        if not ua or not ub:
            continue
        A=set(rows[a][ua[-1]+1:i]);B=set(rows[b][ub[-1]+1:j])
        coeff=[sum(z in A for z in g)-sum(z in B for z in g) for g in outside]
        equations.append(dict(cells=[list(ca),list(cb)],constant=len(A&core)-len(B&core),coefficients=coeff))
        if not any(coeff) and len(A&core)!=len(B&core):
            simple.append(dict(payload_raw_offset=offset,window_count=count,
                               raw_cells=[[names[a],i+offset],[names[b],j+offset]],
                               eyes=[x,y],previous_raw=[ua[-1]+offset,ub[-1]+offset],
                               between_core_counts=[len(A&core),len(B&core)],
                               between_raw_sets=[sorted(A),sorted(B)]))
    assert equations==case['equations']
    result=case['result'];assert result['status']=='ALL_REJECTED' and result['survivors']==[]
    assert result['bits']==len(outside)
    assert len(result['rejections'])==2**len(outside)
    for mask,j in enumerate(result['rejections']):
        assert 0<=j<len(equations)
        bank=core|{x for i,g in enumerate(outside) if mask>>i&1 for x in g}
        a,t=equations[j]['cells'][0];b,u=equations[j]['cells'][1]
        x=rows[a][t];y=rows[b][u]
        previous_a=max(k for k in range(t) if rows[a][k]==x)
        previous_b=max(k for k in range(u) if rows[b][k]==y)
        assert len(set(rows[a][previous_a+1:t])&bank)!=len(set(rows[b][previous_b+1:u])&bank)
        total+=1
assert len(receipt['controls'])==8
assert all(c['status']=='NECESSARY_SURVIVORS' and c['true_partition_retained'] for c in receipt['controls'])

# Exhaust every bank partition/order and four-input word on four distinct
# labels. Check the repeated-card rank identity by direct physical lists.
tiny=0
for bits in range(1,15):
    banks=[[x for x in range(4) if ((bits>>x)&1)==bank] for bank in (0,1)]
    for left in itertools.permutations(banks[0]):
        for right in itertools.permutations(banks[1]):
            moves=[(b,r) for b in (0,1) for r in range(len(banks[b]))]
            for word in itertools.product(moves,repeat=4):
                lists=[list(left),list(right)];seen={};output=[]
                for b,r in word:
                    x=lists[b][r]
                    if x in seen:
                        expected=len(set(output[seen[x]+1:])&set(banks[b]))
                        assert expected==r
                    seen[x]=len(output);output.append(x)
                    lists[b].pop(r);lists[b].insert(0,x)
                tiny+=1
summary=dict(scope='Post-run independent literal certificate extraction, no target refit',
             checked_memberships=total,tiny_physical_words=tiny,simple_certificates=simple,
             receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
             checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(HERE/'audit.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
print('PASS:',total,'membership rejections;',tiny,'tiny physical words')
print(json.dumps(simple[0],indent=2))
