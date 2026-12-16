"""Cycle-index inventories, undirected components and histogram packing."""
from collections import Counter
from functools import lru_cache
import hashlib
import itertools
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WINDOWS=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def lengths(p):
    remaining=set(range(len(p))); out=[]
    while remaining:
        start=min(remaining); seen=set(); x=start
        while x not in seen: seen.add(x); x=p[x]
        assert x==start; remaining-=seen; out.append(len(seen))
    return sorted(out)


def inventory(part):
    order=math.lcm(*part); counts={}
    for power in range(1,order+1):
        if order%power: continue
        factors=[]
        for size in part: factors.extend([size//math.gcd(size,power)]*math.gcd(size,power))
        coefficient=[1,0,0,0]
        for size in factors:
            for k in reversed(range(size,4)): coefficient[k]+=coefficient[k-size]
        count=coefficient[3]-sum(d*c for d,c in counts.items() if power%d==0)
        assert count>=0 and count%power==0; counts[power]=count//power
    out=sorted(d for d,count in counts.items() for _ in range(count))
    assert sum(out)==math.comb(sum(part),3); return out


def signature(m):
    graph={x:set() for x in set(m)|set(m.values())}
    for x,y in m.items(): graph[x].add(y); graph[y].add(x)
    todo=set(graph); closed=[]; paths=[]
    while todo:
        start=min(todo); seen={start}; stack=[start]
        while stack:
            for y in graph[stack.pop()]:
                if y not in seen: seen.add(y); stack.append(y)
        todo-=seen
        if all(x in m and m[x] in seen for x in seen): closed.append(len(seen))
        else: paths.append(len(seen))
    return sorted(closed,reverse=True),sorted(paths,reverse=True)


@lru_cache(None)
def fits(closed,paths,host):
    counts=Counter(host)
    for length in closed:
        counts[length]-=1
        if counts[length]<0: return False
    capacities=tuple(counts.get(k,0) for k in range(1,max(host)+1))
    @lru_cache(None)
    def place(i,state):
        if i==len(paths): return True
        size=paths[i]
        for capacity in range(size,len(state)+1):
            if state[capacity-1]:
                remaining=list(state); remaining[capacity-1]-=1
                if capacity>size: remaining[capacity-size-1]+=1
                if place(i+1,tuple(remaining)): return True
        return False
    return place(0,capacities)


def check(evaluation,types):
    assert len(evaluation['maps'])==len(evaluation['records'])
    for m,r in zip(evaluation['maps'],evaluation['records']):
        m={int(k):v for k,v in m.items()}; assert len(set(m.values()))==len(m)
        closed,paths=signature(m)
        assert r['closed']==closed and r['paths_vertices']==paths
        expected=[t['cards'] for t in types if fits(tuple(closed),tuple(paths),tuple(t['triples']))]
        assert expected==r['allowed']


def transport(rows):
    paths={}
    for name,row in rows.items():
        board=[-1]+list(range(83)); blank=0; path=[]
        for c in row:
            target=board.index(c); path.append((blank,target)); board[blank],board[target]=board[target],board[blank]; blank=target
        paths[name]=path
    maps=[]
    for a,s,e,b,t in WINDOWS:
        pairs=[(x,y) for k in range(e-s) for x,y in zip(paths[a][s+k],paths[b][t+k])]
        m=dict(pairs); assert all(m[x]==y for x,y in pairs); maps.append(m)
    return maps


def main():
    result=json.loads((HERE/'result.json').read_text()); assert result['complete']
    for path,digest in result['hashes'].items(): assert sha(ROOT/path)==digest
    types=result['types']; assert len(types)==30 and len({tuple(t['cards']) for t in types})==30
    for t in types: assert t['triples']==inventory(t['cards']) and sum(t['cards'])==9
    tiny=json.loads((HERE/'tiny.json').read_text()); assert len(tiny)==209
    for case in tiny:
        m={int(k):v for k,v in case['mapping'].items()}; wanted=[]
        for part in ([1,1,1,1],[1,1,2],[1,3],[2,2],[4]):
            host=inventory(part)
            possible=any(lengths(p)==host and all(p[x]==y for x,y in m.items()) for p in itertools.permutations(range(4)))
            if possible: wanted.append(part)
        assert wanted==case['expected']==case['record']['allowed']
    fixtures=json.loads((ROOT/'experiments/triple_intersection_transport/fixtures.json').read_text())
    for f,r in zip(fixtures,result['fixtures'],strict=True):
        assert f['maps']==r['result']['maps']; check(r['result'],types)
        assert r['true_types']==[lengths(p) for p in f['actions']]
        assert all(t in m['allowed'] for t,m in zip(r['true_types'],r['result']['records']))
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full']; assert sum(map(len,corpus.values()))==1036
    sources=json.loads((ROOT/'experiments/moving_triple_blank/sources.json').read_text())
    triples=list(itertools.combinations(range(9),3)); masks=[sum(1<<c for c in t) for t in triples]
    for phase in result['phases']:
        name=phase['name']; rows=corpus if name=='actual' else sources[int(name[-1])]['panels']
        maps=transport(rows); assert maps==[{int(k):v for k,v in m.items()} for m in phase['result']['maps']]
        check(phase['result'],types)
        if name!='actual':
            source=sources[int(name[-1])]; chart=[7]+[masks[source['initial_board'].index(c)] for c in range(83)]
            for m,p,r in zip(maps,phase['true_actions'],phase['result']['records']):
                assert sorted(p)==list(range(9)) and lengths(p) in r['allowed']
                for x,y in m.items(): assert sum(1<<p[c] for c in range(9) if chart[x]>>c&1)==chart[y]
    check(result['negative'],types); assert result['negative']['records'][0]['allowed']==[]
    stutter=result['phases'][0]['result']['records'][3]
    assert stutter['closed']==[1]*10 and stutter['paths_vertices']==[3,2,2]
    assert stutter['allowed']==[[1,1,1,1,1,1,3],[1,1,1,1,1,4]]
    out={'status':'PASS','inventory_types':30,'tiny_exact_oracles':209,'geometric_positives':16,'full_physical_sources':2,
         'actual_type_counts':[len(r['allowed']) for r in result['phases'][0]['result']['records']],
         'actual_stutter_types':stutter['allowed'],'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__))}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))


if __name__=='__main__': main()
