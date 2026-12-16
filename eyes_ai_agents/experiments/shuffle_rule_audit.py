"""Replay in the inverse representation. Certify lower bounds via disjoint panel choices."""
from pathlib import Path
from hashlib import sha256
import json
from collections import Counter
p=Path(__file__)
src=p.parent.parent/'data/corpus.json'
data=json.loads(src.read_bytes())['full']
windows={'H1':('E2',39,'E2',74,32),'H3':('E4',68,'W4',71,34),'H5':('W1',29,'E2',34,28),'W1S':('W1',33,'W1',63,33),'H6':('W1',60,'E2',70,27)}
maps={}
for name,(a,i,b,j,n) in windows.items():
    maps[name]={data[a][i+t]:data[b][j+t] for t in range(int(name=='W1S'),n)}
# If two untouched passages run on the common ordinary permutation, their
# relative label maps extend to powers of the same permutation and commute.
obstructions={}
for changed in ['E1','W1','E2','W2','E3','W3','E4','W4','E5']:
    for f,g,c in [('H1','H3',26),('H3','W1S',26),('H1','W1S',13)]:
        if changed in windows[f][::2][:2]+windows[g][::2][:2]:continue
        F,G=maps[f],maps[g]
        assert F[G[c]]!=G[F[c]]
        obstructions[changed]=[f,g,c,F[c],G[c],F[G[c]],G[F[c]]]
        break
    assert changed in obstructions
def audit(path):
    d=json.loads(path.read_bytes());key=d['key']
    assert sha256(json.dumps(key).encode()).hexdigest()==d['key_hash']
    assert len(key['classes'])==83 and sorted(set(key['classes']))==list(range(len(key['rows'])))
    assert all(sorted(q)==list(range(83)) for q in [key['deck']]+key['rows'])
    assert key['rows'][0]==list(range(1,83))+[0]
    moves=[[q.index(i) for i in range(83)] for q in key['rows']]
    used=set();events=[];total=0
    for k,row in data.items():
        rank=[key['deck'].index(c) for c in range(83)]
        emitted=[]
        for t,h in enumerate(d['inputs'][k]):
            used.add(h);emitted.append(rank.index(h))
            rule=key['classes'][h]
            if rule:events.append((k,t,h))
            rank=[moves[rule][i] for i in rank]
        assert emitted==row
        total+=len(row)
    bad=[];kept=Counter()
    for name,(a,i,b,j,n) in windows.items():
        pairs=list(zip(data[a][i:i+n],data[b][j:j+n]))
        for t,xy in enumerate(pairs):
            if d['inputs'][a][i+t]!=d['inputs'][b][j+t]:
                bad.append((a,i+t,b,j+t))
            else:kept['repeat' if pairs.count(xy)>1 else 'single']+=1
    assert bad==[('W1',33,'W1',63)] and kept=={'repeat':60,'single':93}
    return dict(total=total,used=len(used),events=events,kept=kept,failed=bad,rules=len(moves),changed=[sum(i!=j for i,j in zip(moves[0],r)) for r in moves[1:]])
files=[p.with_name('shuffle_'+s+'.json') for s in ('tree','three_exceptions','two_exceptions','one_exception','two_reads')]
results={f.name:audit(f) for f in files}
best=results[files[-1].name]
assert best['events']==[('E2',25,0),('W4',21,0)] and best['rules']==2
print(best,obstructions)
p.with_suffix('.json').write_text(json.dumps(dict(coordinates='raw zero-based header-inclusive common raw0',obstructions=obstructions,results=results,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [src,p,*files]}),indent=1))
