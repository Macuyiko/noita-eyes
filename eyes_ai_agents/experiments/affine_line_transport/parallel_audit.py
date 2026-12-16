"""Independent corpus-to-certificate replay; no producer imports."""
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
out=json.loads((HERE/'parallel.json').read_bytes())
for name,value in out['hashes'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert sum(map(len,rows.values()))==1036 and len(rows)==9
ops=[]
for a,s,b,t,n in [('E2',39,'E2',74,32),('E4',57,'E5',58,33),
                  ('E4',68,'W4',71,34),('E1',33,'W1',33,17)]:
    edges=[(rows[a][s+i],rows[b][t+i]) for i in range(1,n)]
    op=dict(edges)
    assert len(op)==len(set(op.values())) and all(op[x]==y for x,y in edges)
    ops.append(op)
ops += [{y:x for x,y in op.items()} for op in ops[:]]
assert ops==[{int(x):y for x,y in op.items()} for op in out['ops']]
fixed={13,19,21,42,44,47,49,70}
assert all(ops[3][x]==x for x in fixed)
assert {(x,y) for x,y in ops[3].items() if x!=y}=={(51,26),(26,20),(65,54)}
seeds=[set(x) for x in out['seeds']]
assert seeds[0]==fixed and {frozenset(x) for x in seeds[1:]}=={
    frozenset([51,26,20]),frozenset([65,54])}
assert out['direction_seeds']==[[1,2]]

lines=[]
classes=[]
active=set()

def connected(a,b):
    return any(a in c and b in c for c in classes)


def join(a,b):
    targets=[c for c in classes if a in c or b in c]
    new=set().union(*targets)
    for c in targets:
        classes.remove(c)
    classes.append(new)


for event in out['result']['proof']:
    reason=event['reason']
    if event['kind']=='line':
        i=event['line'];points=set(event['points'])
        assert i==len(lines) and len(points)>=2
        if reason['kind']=='seed':
            assert points==seeds[reason['seed']]
        elif reason['kind']=='image':
            source=lines[reason['parent']];op=ops[reason['op']]
            assert points=={op[x] for x in source if x in op}
        else:
            a,b=reason['parents']
            intersection=lines[a]&lines[b]
            assert len(intersection)>=2 or (intersection and connected(a,b))
            assert points==lines[a]|lines[b]
            active.remove(a);active.remove(b)
        lines.append(points);classes.append({i});active.add(i)
    else:
        a,b=event['left'],event['right']
        if reason['kind']=='seed':
            assert {a,b}=={1,2}
        elif reason['kind']=='same_line':
            c=reason['line']
            assert lines[a]<=lines[c] and lines[b]<=lines[c]
        else:
            u,v=reason['sources'];x,y=reason['images'];op=ops[reason['op']]
            assert connected(u,v) and connected(a,x) and connected(b,y)
            for src,dst in ((u,x),(v,y)):
                image={op[z] for z in lines[src] if z in op}
                assert len(image)>=2 and image<=lines[dst]
        join(a,b)

result=out['result']
assert active==set(result['active'])
if result['status']=='CAPACITY_CONTRADICTION':
    assert any(len(line)>9 for line in lines)
else:
    assert result['status']=='FIXED_POINT'
    assert max(map(len,lines))==result['max_line']<=9
    for a,b in itertools.combinations(active,2):
        intersection=lines[a]&lines[b]
        assert len(intersection)<2 and not (intersection and connected(a,b))
    for op in ops:
        images=[]
        for a in active:
            image={op[x] for x in lines[a] if x in op}
            if len(image)>=2:
                dst=next(b for b in active if image<=lines[b])
                images.append((a,dst))
        for (a,b),(c,d) in itertools.combinations(images,2):
            assert not connected(a,c) or connected(b,d)
print('PASS:',result['status'],len(result['proof']),'proof records; raw maps and terminal condition')
