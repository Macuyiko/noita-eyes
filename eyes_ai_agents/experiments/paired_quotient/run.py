import itertools
import json
from collections import deque
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WINDOWS=(("E2",39,"E2",74,32),("E4",57,"E5",58,33),
         ("E4",68,"W4",71,34),("E1",33,"W1",33,17))
COPIES=(("E2",45),("E2",80),("W1",40),("W1",70))

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def maps(rows,full):
    ops=[];coordinates=[]
    def add(left,right):
        edges=[(rows[a][i],rows[b][j]) for (a,i),(b,j) in zip(left,right,strict=True)]
        mapping=dict(edges)
        assert all(mapping[a]==b for a,b in edges) and len(set(mapping.values()))==len(mapping)
        ops.append(mapping);coordinates.append([left,right])
    for a,s,b,t,n in WINDOWS:
        add([(a,s+i) for i in range(1,n)],[(b,t+i) for i in range(1,n)])
    if full:
        def pos(j,offsets):
            p,s=COPIES[j]
            return [(p,s+i+2*(j>=2 and i>=12)) for i in offsets]
        add(pos(0,range(24)),pos(1,range(24)))
        for block in (range(11),range(12,24)):
            for j in range(1,4):
                add(pos(0,block),pos(j,block))
    return ops,coordinates

def component_paths(ops,seed):
    graph={i:[] for i in range(83)}
    for j,op in enumerate(ops):
        for a,b in op.items():
            graph[a].append((b,j,1));graph[b].append((a,j,-1))
    paths={seed:[]};queue=deque([seed])
    while queue:
        a=queue.popleft()
        for b,j,sign in sorted(graph[a]):
            if b not in paths:
                paths[b]=paths[a]+[(a,b,j,sign)];queue.append(b)
    return paths

def signed(blocks,flips):
    return [2*blocks[i]+(f^flips[i]) for i in range(len(blocks)) for f in range(2)]

def calibrate():
    small=0;large=0
    for m in range(2,42):
        for sign in (1,-1):
            for shift in range(m):
                perm=[(sign*i+shift)%m for i in range(m)]
                identity=perm==list(range(m))
                fixed=sum(i==j for i,j in enumerate(perm))
                assert identity or fixed<=2
                if sign==1:
                    assert identity or fixed==0
                large+=1
                if m<=8:
                    for mask in range(1<<m):
                        eye=signed(perm,[(mask>>i)&1 for i in range(m)])
                        eye_fixed=sum(i==j for i,j in enumerate(eye))
                        chain=any(len({i,eye[i],eye[eye[i]]})==3 for i in range(2*m))
                        assert not (eye_fixed>=5 and chain)
                        if identity:
                            assert all(eye[eye[i]]==i for i in range(2*m))
                        small+=1
    positives=[]
    for m in (6,7):
        blocks=list(range(m));blocks[0],blocks[1]=1,0
        flips=[0,1]+[0]*(m-2)
        stutter=signed(blocks,flips)
        rotation=signed([(i+1)%m for i in range(m)],[0]*m)
        reached={0}
        while True:
            nxt=reached|{p[i] for p in (stutter,rotation) for i in reached}
            if nxt==reached:
                break
            reached=nxt
        assert len(reached)==2*m
        fixed=[i for i,v in enumerate(stutter) if i==v]
        chain=[0,stutter[0],stutter[stutter[0]]]
        assert len(fixed)==2*(m-2) and len(set(chain))==3
        positives.append(dict(cards=m,stutter=stutter,rotation=rotation,fixed=fixed,chain=chain))
    return dict(signed_cases=small,block_cases=large,positive_boundaries=positives)

def main():
    source=ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    controls=calibrate();results=[]
    old=ROOT/'experiments/block_system/matching.json'
    alt=ROOT/'experiments/block_system/alternatives.json'
    matching=json.loads(old.read_bytes());alternatives=json.loads(alt.read_bytes())
    for full in (False,True):
        ops,coords=maps(rows,full)
        paths=component_paths(ops,51)
        stutter=ops[3]
        fixed=sorted(i for i,v in stutter.items() if i==v and i in paths)
        assert stutter[51]==26 and stutter[26]==20
        bound=(len(fixed)+1)//2
        assert len(fixed)==(9 if full else 8)
        raw_fixed=[(a,i,b,j,rows[a][i]) for (a,i),(b,j) in zip(*coords[3],strict=True)
                   if rows[a][i]==rows[b][j] and rows[a][i] in fixed]
        witnesses=[]
        for item in alternatives['results']:
            if item['full']!=full:
                continue
            model=next(r for r in matching['results'] if r['full']==full)
            first=next(m for m in model['models'] if m['n']==item['n'])['fits'][0]['pairs']
            for pairs,completion in zip((first,item['alternative']['pairs']),item['completions'],strict=True):
                perm=completion['permutations'][3]
                index={v:i for i,p in enumerate(pairs) for v in p}
                blockmap=[]
                for pair in pairs:
                    targets={index[perm[v]] for v in pair}
                    assert len(targets)==1
                    blockmap.append(targets.pop())
                assert blockmap!=list(range(len(pairs)))
                actual_fixed=sum(i==v for i,v in enumerate(blockmap))
                assert actual_fixed>=bound
                witnesses.append(dict(n=item['n'],fixed_blocks=actual_fixed,blockmap=blockmap))
        results.append(dict(full=full,maps=[sorted(op.items()) for op in ops],coordinates=coords,
                            component=sorted(paths),fixed=fixed,fixed_raw=raw_fixed,
                            paths={str(x):paths[x] for x in fixed+[26,20]},chain=[51,26,20],
                            minimum_fixed_blocks=bound,existing_completions=witnesses))
        print('full',full,'component',len(paths),'fixed',fixed,'quotient bound',bound,
              'existing minimum',min(w['fixed_blocks'] for w in witnesses),flush=True)
    paths=[source,old,alt,HERE/'PLAN.md',Path(__file__)]
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in paths},calibration=controls,results=results)
    (HERE/'result.json').write_text(json.dumps(output,indent=2)+'\n')

if __name__=='__main__':
    main()
