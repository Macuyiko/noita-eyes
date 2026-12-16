"""Independent checks for separate-token and complemented-bank relaxations."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert len(full)==9 and sum(map(len,full.values()))==1036
names=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
windows=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34),(0,33,1,33,17)]
rows=[full[p][2:] for p in names]
events=[]
canonical=[66]+[x for x in range(83) if x!=66]
for p,row in enumerate(rows):
    deck=canonical[:];records=[]
    for c in row:
        slot=deck.index(c);token=None if slot==0 else (p,canonical[slot])
        if slot:
            deck[0],deck[slot]=deck[slot],deck[0]
        previous=[j for j,e in enumerate(records) if token is not None and e[0]==token]
        start=previous[-1]+1 if previous else 0
        middle={e[0] for e in records[start:] if e[0] is not None}
        records.append((token,bool(previous),middle))
    events.append(records)


def rebuild(count):
    graph={(p,x):set() for p in range(9) for x in range(83) if x!=66}
    pairs=[]
    for a,s,b,t,n in windows[:count]:
        for k in range(1,n):
            ca=(a,s+k-2);cb=(b,t+k-2)
            pairs.append((ca,cb))
            x=events[ca[0]][ca[1]][0];y=events[cb[0]][cb[1]][0]
            assert x is not None and y is not None
            graph[x].add(y);graph[y].add(x)
    groups=[];pending=set(graph)
    while pending:
        found={min(pending)};todo=list(found)
        while todo:
            x=todo.pop()
            for y in graph[x]-found:
                found.add(y);todo.append(y)
        pending-=found;groups.append(sorted(found))
    groups.sort(key=lambda x:x[0]);col={x:i for i,g in enumerate(groups) for x in g}
    equations=[]
    for ca,cb in pairs:
        x,rx,A=events[ca[0]][ca[1]];y,ry,B=events[cb[0]][cb[1]]
        if not(rx and ry):
            continue
        delta=len(A)-len(B);coeff=[0]*len(groups)
        for z in A:
            coeff[col[z]]+=1
        for z in B:
            coeff[col[z]]-=1
        coeff[col[x]]+=delta
        equations.append(dict(cells=[list(ca),list(cb)],coefficients=coeff,rhs=delta))
    return groups,equations


separate=json.loads((HERE/'separate.json').read_bytes())
mirror=json.loads((HERE/'mirror.json').read_bytes())
for receipt in (separate,mirror):
    for name,value in receipt['hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
    assert len(receipt['controls'])==8 and all(c['status']=='PASS' for c in receipt['controls'])
    assert len(receipt['results'])==2

for i,count in enumerate((3,4)):
    groups,equations=rebuild(count)
    problem=separate['results'][i]['problem']
    assert problem['components']==[[list(x) for x in g] for g in groups]
    assert problem['equations']==equations and problem['structural']==[]
    cert=separate['results'][i]['certificate']
    matrix=[[x%2 for x in e['coefficients']]+[e['rhs']%2] for e in equations]
    rank=0
    for col in range(len(groups)):
        pivot=next((j for j in range(rank,len(matrix)) if matrix[j][col]),None)
        if pivot is None:
            continue
        matrix[rank],matrix[pivot]=matrix[pivot],matrix[rank]
        for j in range(rank+1,len(matrix)):
            if matrix[j][col]:
                matrix[j]=[a^b for a,b in zip(matrix[j],matrix[rank])]
        rank+=1
    assert not any(not any(row[:-1]) and row[-1] for row in matrix)
    assert cert==dict(status='NO_PARITY_CONTRADICTION',rank=rank,free=len(groups)-rank)

    labels=[x for x in range(83) if x!=66];index={x:j for j,x in enumerate(labels)}
    def expr(token):
        p,x=token
        return {index[x],82+p}
    expanded=[]
    for g in groups:
        for x in g[1:]:
            ones=expr(g[0])^expr(x)
            expanded.append(dict(coefficients=[int(j in ones) for j in range(91)],rhs=0,
                                 kind='same_bank',keys=[list(g[0]),list(x)]))
    for e in equations:
        ones=set()
        for j,c in enumerate(e['coefficients']):
            if c%2:
                ones ^= expr(groups[j][0])
        expanded.append(dict(coefficients=[int(j in ones) for j in range(91)],rhs=e['rhs']%2,
                             kind='distance',cells=e['cells']))
    m=mirror['results'][i]
    assert m['window_count']==count and m['problem']['equations']==expanded
    c=m['certificate'];assert c['status']=='PARITY_CONTRADICTION'
    total=[0]*91;rhs=0
    assert len(set(c['rows']))==len(c['rows'])
    for j in c['rows']:
        total=[a+b for a,b in zip(total,expanded[j]['coefficients'])]
        rhs+=expanded[j]['rhs']
    assert not any(x%2 for x in total) and rhs%2
print('PASS: independent separate-bank systems and both exact mirror-bank contradiction certificates')
