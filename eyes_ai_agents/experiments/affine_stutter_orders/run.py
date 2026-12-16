import hashlib
import importlib.util
import itertools
import json
import math
import random
import time
from collections import Counter,deque
from functools import lru_cache
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
PRIOR=ROOT/'experiments/affine_axis_completion'
spec=importlib.util.spec_from_file_location('frozen_axis',PRIOR/'run.py')
X=importlib.util.module_from_spec(spec); spec.loader.exec_module(X)
F=X.geometry
ADD=[[F.add(a,b) for b in range(9)] for a in range(9)]; MUL=[[F.mul(a,b) for b in range(9)] for a in range(9)]
NEG=[F.neg(a) for a in range(9)]; POINTS=list(itertools.product(range(9),repeat=2))

def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,value): (HERE/name).write_text(json.dumps(value,indent=2)+'\n')

def cycle_type(permutation):
    seen=set(); counts=Counter()
    for initial in range(len(permutation)):
        if initial in seen: continue
        v=initial; size=0
        while v not in seen: seen.add(v); size+=1; v=permutation[v]
        assert v==initial; counts[size]+=1
    return tuple(sorted(counts.items()))

def inventory():
    counts=Counter(); matrices=representatives=0; ranks=Counter()
    for a,b,c,d in itertools.product(range(9),repeat=4):
        if ADD[MUL[a][d]][NEG[MUL[b][c]]]==0: continue
        matrices+=1
        linear=[ADD[MUL[a][x]][MUL[b][y]]*9+ADD[MUL[c][x]][MUL[d][y]] for x,y in POINTS]
        image={((i//9-linear[i]//9)%3) for i in []} # populated using field subtraction below
        image={(ADD[x][NEG[linear[i]//9]],ADD[y][NEG[linear[i]%9]]) for i,(x,y) in enumerate(POINTS)}
        rank={1:0,9:1,81:2}[len(image)]; ranks[rank]+=1; translations=[(0,0)]
        if rank<2: translations.append(next(p for p in POINTS if p not in image))
        for u,v in translations:
            permutation=[ADD[q//9][u]*9+ADD[q%9][v] for q in linear]; counts[cycle_type(permutation)]+=1; representatives+=1
    assert matrices==5760 and representatives==6471
    types=sorted(counts); axes=[]
    for shape in types:
        if dict(shape).get(1)==9:
            other=[(size,n) for size,n in shape if size!=1]; assert len(other)==1 and other[0][0]*other[0][1]==72
            axes.append(other[0][0])
    assert sorted(axes)==[2,3,4,8]
    return dict(matrices=matrices,representatives=representatives,rank_counts=dict(ranks),types=[list(map(list,t)) for t in types],
        representative_type_counts=[counts[t] for t in types],line_fixing_orders=sorted(axes))

def signature(mapping):
    assert len(mapping)==len(set(mapping.values())); vertices=set(mapping)|set(mapping.values()); indegree=set(mapping.values()); visited=set(); closed=Counter(); paths=[]
    for start in sorted(vertices-indegree):
        v=start; size=1; visited.add(v)
        while v in mapping: v=mapping[v]; size+=1; visited.add(v)
        paths.append(size)
    for start in sorted(vertices-visited):
        if start in visited: continue
        v=start; size=0
        while v not in visited: visited.add(v); size+=1; v=mapping[v]
        assert v==start; closed[size]+=1
    return tuple(sorted(closed.items())),tuple(sorted(paths,reverse=True))

@lru_cache(maxsize=200000)
def pack(items,bins):
    if not items: return True
    if not bins or items[0]>bins[0] or sum(items)>sum(bins): return False
    item=items[0]; tried=set()
    for i,capacity in enumerate(bins):
        if capacity<item or capacity in tried: continue
        tried.add(capacity); remaining=list(bins); remaining[i]-=item
        remaining=tuple(sorted((v for v in remaining if v>=2),reverse=True))
        if pack(items[1:],remaining): return True
    return False

def fits(sig,shape):
    closed,paths=sig; capacities=dict(shape)
    for length,count in closed:
        if capacities.get(length,0)<count: return False
        capacities[length]-=count
    bins=tuple(sorted((length for length,count in capacities.items() for _ in range(count) if length>=2),reverse=True))
    return pack(paths,bins)

def matcher(types):
    @lru_cache(maxsize=200000)
    def compatible(sig): return any(fits(sig,shape) for shape in types)
    return compatible

def period(mapping,d,axis):
    out=dict(mapping); added=[]
    while True:
        changed=False; incoming=set(out.values()); vertices=set(out)|incoming
        for start in sorted(vertices-incoming):
            path=[start]; v=start
            while v in out: v=out[v]; path.append(v)
            if len(path)>d: return None,added,dict(kind='LONG_PATH',path=path,period=d)
            if len(path)==d:
                out[path[-1]]=path[0]; added.append([path[-1],path[0]]); changed=True
        sig=signature(out)
        for length,count in sig[0]:
            if length!=1 and length!=d: return None,added,dict(kind='WRONG_CYCLE',length=length,period=d)
        if not changed: break
    assert all(out[x]==x for x in axis)
    return out,added,None

def search(direct,labels,compatible,depth=8,minimum=5,cap=50000,seconds=5):
    generators=direct+[{v:k for k,v in op.items()} for op in direct]; count=len(direct)
    initial=tuple((x,x) for x in sorted(labels)); queue=deque([(initial,-1,())]); seen={(initial,-1)}; start=time.monotonic()
    stats=dict(retained=1,expanded=0,attempted=0,pruned=0,duplicates=0,max_depth=0,at_depth_limit=0)
    while queue:
        if time.monotonic()-start>seconds: return dict(status='UNKNOWN_TIME',stats=stats)
        mapping,last,word=queue.popleft()
        if len(word)==depth: stats['at_depth_limit']+=1; continue
        stats['expanded']+=1
        for j,op in enumerate(generators):
            if last>=0 and j==(last+count)%len(generators): continue
            stats['attempted']+=1; new=tuple((x,op[y]) for x,y in mapping if y in op)
            if len(new)<minimum: stats['pruned']+=1; continue
            state=(new,j)
            if state in seen: stats['duplicates']+=1; continue
            if len(seen)>=cap: return dict(status='UNKNOWN_STATES',stats=stats)
            seen.add(state); nextword=word+(j,); stats['retained']+=1; stats['max_depth']=max(stats['max_depth'],len(nextword))
            sig=signature(dict(new))
            if not compatible(sig): return dict(status='CYCLE_TYPE_CONTRADICTION',word=nextword,mapping=new,signature=sig,stats=stats)
            queue.append((new,j,nextword))
    return dict(status='NO_OBSTRUCTION_BOUNDED' if stats['at_depth_limit'] else 'NO_OBSTRUCTION_EXHAUSTED',stats=stats)

def packing_oracles():
    tested=0
    for n in [3,4,5]:
        permutations=list(itertools.permutations(range(n))); shapes=sorted({cycle_type(p) for p in permutations}); partials=set()
        for p in permutations:
            for mask in range(1<<n): partials.add(tuple((x,p[x]) for x in range(n) if mask>>x&1))
        for partial in partials:
            possible={cycle_type(p) for p in permutations if all(p[x]==y for x,y in partial)}; sig=signature(dict(partial))
            for shape in shapes: assert fits(sig,shape)==(shape in possible); tested+=1
    return tested

def small_signatures(types):
    # Enumerate multisets of closed cycle lengths and open path edge lengths.
    def partitions(total,minimum=1):
        if total==0: yield ()
        for a in range(minimum,total+1):
            for tail in partitions(total-a,a): yield (a,)+tail
    checked=0
    for edges in range(5):
        for closed_edges in range(edges+1):
            for cycles in partitions(closed_edges):
                for path_edges in partitions(edges-closed_edges):
                    sig=(tuple(sorted(Counter(cycles).items())),tuple(sorted((a+1 for a in path_edges),reverse=True)))
                    assert any(fits(sig,shape) for shape in types); checked+=1
    return checked

def direct_words(maps,labels,compatible,depth):
    gs=maps+[{y:x for x,y in m.items()} for m in maps]; k=len(maps)
    for size in range(1,depth+1):
        for word in itertools.product(range(len(gs)),repeat=size):
            if any(b==(a+k)%len(gs) for a,b in zip(word,word[1:])): continue
            result={}
            for x in labels:
                y=x
                for letter in word:
                    if y not in gs[letter]: break
                    y=gs[letter][y]
                else: result[x]=y
            if not compatible(signature(result)): return True
    return False

def tiny_words():
    shapes=[((1,4),),((1,2),(2,1)),((2,2),),((4,1),)]; compatible=matcher(shapes); rng=random.Random(675100); out=[]
    for i in range(24):
        maps=[]
        for j in range(2):
            p=rng.sample(range(4),4); maps.append(dict(enumerate(p)))
        r=search(maps,range(4),compatible,depth=4,minimum=1); expected=direct_words(maps,range(4),compatible,4)
        assert (r['status']=='CYCLE_TYPE_CONTRADICTION')==expected; out.append(dict(maps=maps,result=r,expected=expected))
    negative=[{0:1,1:0,2:2,3:3},{0:0,1:2,2:1,3:3}]; r=search(negative,range(4),compatible,minimum=1)
    assert r['status']=='CYCLE_TYPE_CONTRADICTION' and len(r['word'])==2
    return dict(cases=out,negative=dict(maps=negative,result=r))

def main():
    inv=inventory(); save('inventory.json',inv); types=[tuple(map(tuple,shape)) for shape in inv['types']]; compatible=matcher(types)
    preflight=dict(packing_oracles=packing_oracles(),small_domain_signatures=small_signatures(types),words=tiny_words()); save('preflight.json',preflight)
    print('inventory',len(types),'types; exact packing/word/pruning oracles PASS',flush=True)
    controls=[]
    for j,plant in enumerate(json.loads((PRIOR/'controls.json').read_bytes())):
        direct=[{int(x):y for x,y in op.items()} for op in plant['direct']]; case=plant['trial']['case']; ops=X.branch_maps(direct,case); d=3 if j%4<2 else 4
        completed,added,failure=period(ops[3],d,set(case['axis'])); assert failure is None; ops[3]=completed
        result=search(ops[:4],set(range(83))-set(case['extras']),compatible); assert result['status']!='CYCLE_TYPE_CONTRADICTION'
        controls.append(dict(case=case,period=d,added=added,result=result))
    save('controls.json',controls)
    prior=json.loads((PRIOR/'target.json').read_bytes())['results']; survivors=[r for r in prior if r['result']['status']=='FIXED_POINT']; assert len(survivors)==84
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; assert sum(map(len,rows.values()))==1036; base=X.geometry.maps(rows)[0][:4]
    jobs=[(r['case'],d) for r in survivors for d in [3,4,8]]; results=[]; start=time.monotonic()
    for j,(case,d) in enumerate(jobs):
        if time.monotonic()-start>600: break
        ops=X.branch_maps(base,case); completed,added,failure=period(ops[3],d,set(case['axis'])); record=dict(case=case,period=d,added=added)
        if failure: record.update(status='PERIOD_CONTRADICTION',failure=failure)
        else:
            ops[3]=completed
            if added:
                geometry_case=X.run_case(ops[:4],case); record['geometry']=geometry_case
                if geometry_case['result']['status']=='CAPACITY_CONTRADICTION':
                    record['status']='GEOMETRY_CONTRADICTION'; results.append(record); continue
            result=search(ops[:4],set(range(83))-set(case['extras']),compatible); record.update(status=result['status'],search=result)
        results.append(record)
        if j%30==0: print('branch',j+1,'of252',record['status'],'elapsed',time.monotonic()-start,flush=True)
    save('target.json',dict(results=results,unstarted=[dict(case=c,period=d) for c,d in jobs[len(results):]],seconds=time.monotonic()-start))
    statuses=dict(Counter(r['status'] for r in results))
    paths=[ROOT/'data/corpus.json',PRIOR/'run.py',PRIOR/'target.json',PRIOR/'audit.py',PRIOR/'audit.json',PRIOR/'controls.json',
        ROOT/'experiments/affine_line_transport/run.py',ROOT/'experiments/affine_line_transport/parallel.py',HERE/'PLAN.md',Path(__file__),HERE/'inventory.json',HERE/'preflight.json',HERE/'controls.json',HERE/'target.json']
    save('result.json',dict(jobs=252,completed=len(results),statuses=statuses,unstarted=252-len(results),hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}))
    print(statuses,'unstarted',252-len(results),flush=True)

if __name__=='__main__': main()
