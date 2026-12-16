import hashlib
import importlib.util
import itertools
import json
from collections import Counter,deque
from functools import lru_cache
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; PRIOR=ROOT/'experiments/affine_axis_completion'
spec=importlib.util.spec_from_file_location('independent_axis_replay',PRIOR/'audit.py')
Y=importlib.util.module_from_spec(spec); spec.loader.exec_module(Y)
ADD=[[Y.add(a,b) for b in range(9)] for a in range(9)]; MUL=[[Y.mul(a,b) for b in range(9)] for a in range(9)]; NEG=[Y.neg(a) for a in range(9)]
POINTS=list(itertools.product(range(9),repeat=2))

def profile(permutation):
    marked=bytearray(len(permutation)); counts=Counter()
    for start in range(len(permutation)):
        if marked[start]: continue
        x=start; length=0
        while not marked[x]: marked[x]=1; length+=1; x=permutation[x]
        assert x==start; counts[length]+=1
    return tuple(sorted(counts.items()))

def full_inventory():
    translations=[[ADD[x][u]*9+ADD[y][v] for x,y in POINTS] for u,v in POINTS]
    counts=Counter(); matrix_count=0
    for a,b,c,d in itertools.product(range(9),repeat=4):
        if ADD[MUL[a][d]][NEG[MUL[b][c]]]==0: continue
        matrix_count+=1
        linear=[ADD[MUL[a][x]][MUL[b][y]]*9+ADD[MUL[c][x]][MUL[d][y]] for x,y in POINTS]
        assert len(set(linear))==81
        for translation in translations: counts[profile([translation[i] for i in linear])]+=1
    assert matrix_count==5760 and sum(counts.values())==466560
    return counts

def components(mapping):
    adjacent={x:set() for x in set(mapping)|set(mapping.values())}
    for x,y in mapping.items(): adjacent[x].add(y); adjacent[y].add(x)
    unused=set(adjacent); cycles=Counter(); paths=[]; images=set(mapping.values())
    while unused:
        start=min(unused); found={start}; stack=[start]
        while stack:
            for x in adjacent[stack.pop()]:
                if x not in found: found.add(x); stack.append(x)
        unused-=found
        if all(x in mapping and x in images for x in found): cycles[len(found)]+=1
        else: paths.append(len(found))
    return tuple(sorted(cycles.items())),tuple(sorted(paths,reverse=True))

@lru_cache(maxsize=200000)
def allocate(items,capacities):
    if not items: return True
    if sum(length*count for length,count in capacities)<sum(items): return False
    item=items[0]
    for capacity,count in capacities:
        if capacity<item: continue
        remaining=dict(capacities); remaining[capacity]-=1
        if not remaining[capacity]: del remaining[capacity]
        leftover=capacity-item
        if leftover>=2: remaining[leftover]=remaining.get(leftover,0)+1
        if allocate(items[1:],tuple(sorted(remaining.items(),reverse=True))): return True
    return False

def accepts(signature,shape):
    observed,chains=signature; remaining=dict(shape)
    for length,count in observed:
        available=remaining.get(length,0)
        if count>available: return False
        remaining[length]=available-count
    return allocate(chains,tuple(sorted(((length,count) for length,count in remaining.items() if length>=2 and count),reverse=True)))

def matcher(types):
    @lru_cache(maxsize=200000)
    def compatible(signature): return any(accepts(signature,shape) for shape in types)
    return compatible

def exact_small():
    tested=0
    for n in [3,4,5]:
        full=list(itertools.permutations(range(n))); shapes=sorted({profile(p) for p in full}); partials=set()
        for p in full:
            for subset in range(1<<n): partials.add(tuple((i,p[i]) for i in range(n) if subset>>i&1))
        for partial in partials:
            observed={profile(p) for p in full if all(p[x]==y for x,y in partial)}
            sig=components(dict(partial))
            for shape in shapes: assert accepts(sig,shape)==(shape in observed); tested+=1
    return tested

def small_pruning(types):
    def partitions(n,low=1):
        if not n: yield ()
        for first in range(low,n+1):
            for tail in partitions(n-first,first): yield (first,)+tail
    count=0
    for total in range(5):
        for cycle_edges in range(total+1):
            for cycle_sizes in partitions(cycle_edges):
                for chain_edges in partitions(total-cycle_edges):
                    sig=(tuple(sorted(Counter(cycle_sizes).items())),tuple(sorted((n+1 for n in chain_edges),reverse=True)))
                    assert any(accepts(sig,shape) for shape in types); count+=1
    return count

def array_search(direct,labels,compatible,depth=8,minimum=5):
    gens=direct+[{y:x for x,y in op.items()} for op in direct]; k=len(direct); arrays=[tuple(op.get(x,-1) for x in range(83)) for op in gens]
    initial=tuple(x if x in labels else -1 for x in range(83)); queue=deque([(initial,-1,())]); seen={(initial,-1)}
    stats=dict(retained=1,expanded=0,attempted=0,pruned=0,duplicates=0,max_depth=0,at_depth_limit=0)
    while queue:
        current,last,word=queue.popleft()
        if len(word)==depth: stats['at_depth_limit']+=1; continue
        stats['expanded']+=1
        for j,op in enumerate(arrays):
            if last>=0 and j==(last+k)%len(gens): continue
            stats['attempted']+=1; changed=tuple(op[y] if y>=0 else -1 for y in current)
            mapping={x:y for x,y in enumerate(changed) if y>=0}
            if len(mapping)<minimum: stats['pruned']+=1; continue
            state=(changed,j)
            if state in seen: stats['duplicates']+=1; continue
            seen.add(state); nextword=word+(j,); stats['retained']+=1; stats['max_depth']=max(stats['max_depth'],len(nextword))
            if not compatible(components(mapping)): return dict(status='CYCLE_TYPE_CONTRADICTION',word=list(nextword),mapping=sorted(map(list,mapping.items())),stats=stats)
            queue.append((changed,j,nextword))
    return dict(status='NO_OBSTRUCTION_BOUNDED' if stats['at_depth_limit'] else 'NO_OBSTRUCTION_EXHAUSTED',stats=stats)

def complete(mapping,period,axis):
    out=mapping.copy(); inferred=set()
    while True:
        addition={}
        for start in sorted(out):
            if start in axis: continue
            path=[start]
            for step in range(period-1):
                if path[-1] not in out: break
                path.append(out[path[-1]])
            if len(path)==period and len(set(path))==period:
                last=path[-1]
                if last in out: assert out[last]==start
                else: addition[last]=start
        if not addition: break
        for x,y in addition.items():
            assert y not in out.values(); out[x]=y; inferred.add((x,y))
    assert accepts(components(out),((1,9),(period,72//period)))
    return out,inferred

def control_transform(plant):
    points={int(x):tuple(p) for x,p in plant['point'].items()}; extras=set(plant['extras']); op={int(x):y for x,y in plant['direct'][3].items() if int(x) not in extras}
    domain=list(op); a=domain[0]; b=next(x for x in domain if x!=a); origin=points[a]
    c=next(x for x in domain if Y.cross(Y.vector(origin,points[b]),Y.vector(origin,points[x])))
    p,q=Y.vector(origin,points[b]),Y.vector(origin,points[c]); u,v=Y.vector(points[op[a]],points[op[b]]),Y.vector(points[op[a]],points[op[c]])
    det=Y.cross(p,q); inverse=next(t for t in range(1,9) if Y.mul(det,t)==1); labels={p:x for x,p in points.items()}; full={}
    for x,point in points.items():
        w=Y.vector(origin,point); alpha=Y.mul(Y.cross(w,q),inverse); beta=Y.mul(Y.cross(p,w),inverse)
        target=tuple(Y.add(points[op[a]][i],Y.add(Y.mul(alpha,u[i]),Y.mul(beta,v[i]))) for i in range(2)); full[x]=labels[target]
    return full

def main():
    receipt=json.loads((HERE/'result.json').read_bytes())
    for path,h in receipt['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    inv=json.loads((HERE/'inventory.json').read_bytes()); full=full_inventory(); types=sorted(full)
    assert types==[tuple(map(tuple,t)) for t in inv['types']] and len(types)==24
    print('all466560 affine elements independently enumerated PASS',flush=True)
    small=json.loads((HERE/'preflight.json').read_bytes()); assert exact_small()==small['packing_oracles'] and small_pruning(types)==small['small_domain_signatures']
    d4types=[((1,4),),((1,2),(2,1)),((2,2),),((4,1),)]; d4=matcher(d4types)
    for item in small['words']['cases']+[small['words']['negative']]:
        maps=[{int(x):y for x,y in op.items()} for op in item['maps']]; rebuilt=array_search(maps,set(range(4)),d4,4 if 'expected' in item else 8,1)
        assert rebuilt['status']==item['result']['status'] and rebuilt['stats']==item['result']['stats']
        generators=maps+[{y:x for x,y in op.items()} for op in maps]; found=False
        for length in range(1,5):
            for word in itertools.product(range(4),repeat=length):
                if any(b==(a+2)%4 for a,b in zip(word,word[1:])): continue
                permutation=[]
                for x in range(4):
                    for letter in word: x=generators[letter][x]
                    permutation.append(x)
                if profile(permutation) not in d4types: found=True; break
            if found: break
        assert found==(rebuilt['status']=='CYCLE_TYPE_CONTRADICTION')
        if 'expected' in item: assert found==item['expected']
    compatible=matcher(types); controls=json.loads((HERE/'controls.json').read_bytes()); fixtures=json.loads((PRIOR/'controls.json').read_bytes())
    for plant,item in zip(fixtures,controls):
        direct=[{int(x):y for x,y in op.items()} for op in plant['direct']]; ops=Y.branch(direct,item['case'])
        completed,added=complete(ops[3],item['period'],set(item['case']['axis'])); assert added==set(map(tuple,item['added']))
        truth=control_transform(plant); assert all(truth[x]==y for x,y in completed.items())
        ops[3]=completed; rebuilt=array_search(ops[:4],set(range(83))-set(item['case']['extras']),compatible)
        assert rebuilt['status']==item['result']['status'] and rebuilt['stats']==item['result']['stats']
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; assert sum(map(len,rows.values()))==1036; direct=[]
    for a,u,b,v,l in Y.WINDOWS:
        pairs=list(zip(rows[a][u+1:u+l],rows[b][v+1:v+l])); mapping=dict(pairs); assert all(mapping[x]==y for x,y in pairs); direct.append(mapping)
    old=json.loads((PRIOR/'target.json').read_bytes())['results']; expected=[(item['case'],period) for item in old if item['result']['status']=='FIXED_POINT' for period in [3,4,8]]
    target=json.loads((HERE/'target.json').read_bytes()); assert not target['unstarted'] and len(target['results'])==252
    stats=Counter(); added_all=set(); geometry_records=0
    for (case,period),item in zip(expected,target['results']):
        assert item['case']==case and item['period']==period
        ops=Y.branch(direct,case); completed,added=complete(ops[3],period,set(case['axis'])); assert added==set(map(tuple,item['added'])); added_all|=added
        ops[3]=completed; fullops=ops[:4]+[{y:x for x,y in op.items()} for op in ops[:4]]
        if added: geometry_records+=Y.replay(item['geometry'],fullops)
        rebuilt=array_search(ops[:4],set(range(83))-set(case['extras']),compatible)
        assert rebuilt['status']==item['status']==item['search']['status'] and rebuilt['stats']==item['search']['stats']
        stats[item['status']]+=1
    assert dict(stats)==receipt['statuses'] and receipt['unstarted']==0
    out=dict(status='PASS',full_affine_elements=sum(full.values()),cycle_types=len(types),packing_oracles=small['packing_oracles'],small_domain_signatures=small['small_domain_signatures'],
        tiny_word_cases=24,controls=len(controls),target_branches=252,statuses=dict(stats),inferred_edges=sorted(map(list,added_all)),geometry_proof_records=geometry_records,
        no_embedding_or_key=True,full_type_counts=[[list(map(list,t)),full[t]] for t in types],
        receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps({k:v for k,v in out.items() if k!='full_type_counts'}))

if __name__=='__main__': main()
