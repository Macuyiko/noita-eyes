import hashlib
import itertools
import json
import random
from pathlib import Path

from run import ROOT, HERE, add, neg, mul, maps, collinear


def closure(ops, seeds, direction_seeds, cap=20000):
    lines, parent, proof = [], [], []
    active = []

    def root(i):
        while parent[i] != i:
            i = parent[i]
        return i

    def union(a,b,reason):
        ra,rb = root(a),root(b)
        if ra == rb:
            return False
        proof.append(dict(kind='parallel', left=a, right=b, reason=reason))
        parent[rb] = ra
        return True

    def new_line(points,reason):
        i = len(lines)
        lines.append(set(points));parent.append(i);active.append(i)
        proof.append(dict(kind='line', line=i, points=sorted(points), reason=reason))
        return i

    for i,points in enumerate(seeds):
        new_line(points,dict(kind='seed',seed=i))
    for a,b in direction_seeds:
        union(a,b,dict(kind='seed'))
    while True:
        changed = False
        # Merge parallel intersecting lines, or lines sharing two points.
        while True:
            pair = next(((a,b) for a,b in itertools.combinations(active,2)
                         if len(lines[a]&lines[b]) >= 2 or
                         (root(a)==root(b) and lines[a]&lines[b])),None)
            if pair is None:
                break
            a,b = pair
            merged = lines[a] | lines[b]
            c = new_line(merged,dict(kind='merge',parents=[a,b]))
            union(a,b,dict(kind='same_line',line=c))
            union(a,c,dict(kind='same_line',line=c))
            active.remove(a);active.remove(b)
            changed = True
            if len(merged) > 9:
                return dict(status='CAPACITY_CONTRADICTION',proof=proof,active=active)
        for j,op in enumerate(ops):
            images = []
            for a in list(active):
                image = {op[x] for x in lines[a] if x in op}
                if len(image) < 2:
                    continue
                b = next((b for b in active if image <= lines[b]),None)
                if b is None:
                    b = new_line(image,dict(kind='image',parent=a,op=j))
                    changed = True
                images.append((a,b))
            by_direction = {}
            for a,b in images:
                r = root(a)
                if r in by_direction:
                    c,d = by_direction[r]
                    if union(b,d,dict(kind='transport',op=j,sources=[a,c],images=[b,d])):
                        changed = True
                else:
                    by_direction[r] = (a,b)
        if len(proof) >= cap:
            return dict(status='UNKNOWN_CAP',proof=proof,active=active)
        if not changed:
            return dict(status='FIXED_POINT',proof=proof,active=active,
                        max_line=max(map(len,lines)),line_count=len(lines),
                        direction_classes=len({root(i) for i in active}))


def seeded(ops, fixed):
    stutter = ops[3]
    nonstationary = [(x,y) for x,y in stutter.items() if x != y]
    trajectories = []
    for x,y in nonstationary:
        points = {x,y}
        z = y
        while z in stutter and stutter[z] not in points:
            z = stutter[z];points.add(z)
        trajectories.append(points)
    # Equal sets need only one seed; subset seeds are harmless but redundant.
    trajectories = [s for i,s in enumerate(trajectories)
                    if not any(s < t or (s==t and k<i) for k,t in enumerate(trajectories))]
    seeds = [set(fixed)]+trajectories
    return seeds,[(1,i) for i in range(2,len(seeds))]


def replay(result,ops,seeds,direction_seeds,geometry=None):
    lines,parent = [],[]
    def root(i):
        while parent[i]!=i:
            i=parent[i]
        return i
    for step in result['proof']:
        if step['kind']=='line':
            i=step['line'];reason=step['reason'];points=set(step['points'])
            assert i==len(lines)
            if reason['kind']=='seed':
                assert points==seeds[reason['seed']]
            elif reason['kind']=='image':
                op=ops[reason['op']]
                assert points=={op[x] for x in lines[reason['parent']] if x in op}
            else:
                a,b=reason['parents']
                intersection=lines[a]&lines[b]
                assert len(intersection)>=2 or (intersection and root(a)==root(b))
                assert points==lines[a]|lines[b]
            assert len(points)>=2
            if geometry:
                assert collinear([geometry[x] for x in points])
            lines.append(points);parent.append(i)
        else:
            a,b=step['left'],step['right'];reason=step['reason']
            if reason['kind']=='seed':
                assert any(root(a)==root(x) and root(b)==root(y) or
                           root(a)==root(y) and root(b)==root(x) for x,y in direction_seeds)
            elif reason['kind']=='same_line':
                c=reason['line']
                assert lines[a]<=lines[c] and lines[b]<=lines[c]
            else:
                x,y=reason['sources'];u,v=reason['images'];op=ops[reason['op']]
                assert root(x)==root(y)
                assert root(a)==root(u) and root(b)==root(v)
                for src,dst in ((x,u),(y,v)):
                    image={op[z] for z in lines[src] if z in op}
                    assert len(image)>=2 and image<=lines[dst]
            if geometry:
                x,y=sorted(lines[a])[:2];u,v=sorted(lines[b])[:2]
                dx,dy=(add(geometry[y][k],neg(geometry[x][k])) for k in (0,1))
                ex,ey=(add(geometry[v][k],neg(geometry[u][k])) for k in (0,1))
                assert mul(dx,ey)==mul(dy,ex)
            parent[root(b)]=root(a)
    if result['status']=='CAPACITY_CONTRADICTION':
        assert max(map(len,lines))>9
    return lines


def plant(seed):
    rng=random.Random(seed)
    labels=rng.sample(range(83),81)
    points=[(x,y) for x in range(9) for y in range(9)]
    geometry=dict(zip(labels,points));inverse={p:x for x,p in geometry.items()}
    fixed={inverse[x,0] for x in range(8)}
    ops=[]
    for j in range(4):
        if j==3:
            a,b,c,d,u,v=1,1,0,(1 if seed%2==0 else 3),0,0
        else:
            while True:
                a,b,c,d=[rng.randrange(9) for _ in range(4)]
                if add(mul(a,d),neg(mul(b,c))):
                    break
            u,v=rng.randrange(9),rng.randrange(9)
        op={}
        for label in (labels if j==3 else rng.sample(labels,35)):
            x,y=geometry[label]
            out=(add(add(mul(a,x),mul(b,y)),u),add(add(mul(c,x),mul(d,y)),v))
            op[label]=inverse[out]
        ops.append(op)
    ops += [{y:x for x,y in p.items()} for p in ops[:]]
    return ops,fixed,geometry


def main():
    controls=[]
    for i in range(8):
        ops,fixed,geometry=plant(626000+i)
        seeds,directions=seeded(ops,fixed)
        result=closure(ops,seeds,directions)
        assert result['status']=='FIXED_POINT'
        replay(result,ops,seeds,directions,geometry)
        controls.append(dict(seed=626000+i,status=result['status'],steps=len(result['proof'])))
        print('control',i,len(result['proof']),flush=True)
    negative_seeds=[set(range(8)),{0,8,9}]
    negative=closure([],negative_seeds,[(0,1)])
    assert negative['status']=='CAPACITY_CONTRADICTION'
    replay(negative,[],negative_seeds,[(0,1)])
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    ops,fixed,component=maps(rows)
    seeds,directions=seeded(ops,fixed)
    result=closure(ops,seeds,directions)
    replay(result,ops,seeds,directions)
    rename=random.Random(626100).sample(range(83),83)
    renamed_ops=[{rename[x]:rename[y] for x,y in p.items()} for p in ops]
    renamed_seeds=[{rename[x] for x in s} for s in seeds]
    renamed=closure(renamed_ops,renamed_seeds,directions)
    replay(renamed,renamed_ops,renamed_seeds,directions)
    assert renamed['status']==result['status']
    files=[ROOT/'data/corpus.json',HERE/'run.py',HERE/'PARALLEL_PLAN.md',Path(__file__)]
    out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
             coordinates='zero-based header-inclusive half-open',full_corpus_symbols=1036,
             ops=ops,seeds=[sorted(s) for s in seeds],direction_seeds=directions,
             result=result,controls=controls,negative=negative,
             rename_status=renamed['status'])
    (HERE/'parallel.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(result['status'],len(result['proof']),flush=True)


if __name__=='__main__':
    main()
