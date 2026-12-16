import collections
import functools
import hashlib
import itertools
import json
import math
from pathlib import Path
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WINDOWS=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def partitions(n,minimum=1):
    if not n: yield ()
    for k in range(minimum,n+1):
        for rest in partitions(n-k,k): yield (k,)+rest


def permutation(part):
    out=[]; offset=0
    for size in part:
        out.extend(offset+(i+1)%size for i in range(size)); offset+=size
    return out


def cycle_type(p):
    unseen=set(range(len(p))); lengths=[]
    while unseen:
        start=min(unseen); x=start; cycle=[]
        while x not in cycle: cycle.append(x); x=p[x]
        assert x==start; unseen.difference_update(cycle); lengths.append(len(cycle))
    return tuple(sorted(lengths))


def inventory(part):
    p=permutation(part); triples=list(itertools.combinations(range(len(p)),3))
    action=[triples.index(tuple(sorted(p[x] for x in t))) for t in triples]
    return cycle_type(action)


def signature(m):
    vertices=set(m)|set(m.values()); seen=set(); paths=[]; closed=[]
    for start in sorted(set(m)-set(m.values())):
        x=start; path=[x]; seen.add(x)
        while x in m: x=m[x]; path.append(x); seen.add(x)
        paths.append(len(path))
    for start in sorted(vertices-seen):
        if start in seen: continue
        x=start; cycle=[]
        while x not in seen: seen.add(x); cycle.append(x); x=m[x]
        assert x==start; closed.append(len(cycle))
    return tuple(sorted(closed,reverse=True)),tuple(sorted(paths,reverse=True))


@functools.lru_cache(None)
def fits(closed,paths,host):
    counts=collections.Counter(host)
    for length in closed:
        counts[length]-=1
        if counts[length]<0: return False
    bins=tuple(sorted(counts.elements(),reverse=True))
    @functools.lru_cache(None)
    def place(i,capacities):
        if i==len(paths): return True
        item=paths[i]; previous=None
        for j,room in enumerate(capacities):
            if room<item or room==previous: continue
            previous=room; remaining=list(capacities); remaining[j]-=item
            if place(i+1,tuple(sorted((r for r in remaining if r),reverse=True))): return True
        return False
    return place(0,bins)


def evaluate(maps,types):
    started=time.monotonic(); records=[]
    for m in maps:
        closed,paths=signature(m)
        records.append({'closed':closed,'paths_vertices':paths,
                        'allowed':[list(part) for part,host in types if fits(closed,paths,host)]})
        assert time.monotonic()-started<180
    return {'maps':maps,'records':records,'seconds':time.monotonic()-started}


def maps_from_rows(rows):
    edges={}
    for name,row in rows.items():
        location=list(range(1,84)); blank=0; path=[]
        for c in row:
            target=location[c]; path.append([blank,target]); location[c],blank=blank,target
        edges[name]=path
    maps=[]
    for a,s,e,b,t in WINDOWS:
        m={}
        for k in range(e-s):
            for x,y in zip(edges[a][s+k],edges[b][t+k]):
                assert x not in m or m[x]==y
                m[x]=y
        assert len(set(m.values()))==len(m); maps.append(m)
    return maps


def true_actions(source):
    def head(word):
        current=list(range(9))
        allowed=[p for p in itertools.combinations(range(9),3) if p not in ((0,1,2),(3,4,5),(0,3,4),(0,1,3))]
        for move in word:
            p=allowed[move]; current=[current[i] for i in list(p)+[i for i in range(9) if i not in p]]
        return current
    actions=[]
    for a,s,e,b,t in WINDOWS:
        left,right=head(source['inputs'][a][:s]),head(source['inputs'][b][:t])
        assert source['inputs'][a][s:e]==source['inputs'][b][t:t+e-s]
        actions.append([right[left.index(c)] for c in range(9)])
    return actions


def tiny():
    types=[(p,inventory(p)) for p in partitions(4)]; records=[]
    perms=list(itertools.permutations(range(4)))
    for size in range(5):
        for domain in itertools.combinations(range(4),size):
            for values in itertools.permutations(range(4),size):
                m=dict(zip(domain,values)); result=evaluate([m],types)['records'][0]
                expected=[]
                for part,host in types:
                    if any(cycle_type(p)==host and all(p[x]==y for x,y in m.items()) for p in perms): expected.append(list(part))
                assert result['allowed']==expected
                records.append({'mapping':m,'expected':expected,'record':result})
    assert len(records)==209
    return records


def main():
    started=time.monotonic(); paths=[ROOT/'data/corpus.json',ROOT/'experiments/moving_triple_blank/sources.json',ROOT/'experiments/triple_intersection_transport/fixtures.json',HERE/'PLAN.md',Path(__file__)]
    hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths}
    types=[(p,inventory(p)) for p in partitions(9)]; assert len(types)==30
    small=tiny(); (HERE/'tiny.json').write_text(json.dumps(small,indent=2)+'\n')
    fixtures=[]
    for f in json.loads(paths[2].read_text()):
        maps=[{int(k):v for k,v in m.items()} for m in f['maps']]; result=evaluate(maps,types)
        true_types=[cycle_type(p) for p in f['actions']]
        assert all(list(p) in r['allowed'] for p,r in zip(true_types,result['records']))
        fixtures.append({'true_types':true_types,'result':result})
    corpus=json.loads(paths[0].read_text())['full']; assert sum(map(len,corpus.values()))==1036
    sources=json.loads(paths[1].read_text()); phases=[]
    for name,rows in [('actual',corpus)]+[(f'source_{j}',s['panels']) for j,s in enumerate(sources)]:
        result=evaluate(maps_from_rows(rows),types); phase={'name':name,'result':result}
        if name!='actual':
            actions=true_actions(sources[int(name[-1])]); phase['true_actions']=actions
            assert all(list(cycle_type(p)) in r['allowed'] for p,r in zip(actions,result['records']))
        phases.append(phase)
        print(name,'allowed types',[len(r['allowed']) for r in result['records']],flush=True)
    negative=evaluate([{i:(i+1)%84 for i in range(84)}],types)
    assert not negative['records'][0]['allowed']
    hashes[str((HERE/'tiny.json').relative_to(ROOT)).replace('\\','/')]=sha(HERE/'tiny.json')
    assert all(sha(ROOT/path)==digest for path,digest in hashes.items())
    out={'complete':True,'hashes':hashes,'types':[{'cards':p,'triples':host} for p,host in types],
         'fixtures':fixtures,'phases':phases,'negative':negative,'seconds':time.monotonic()-started}
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')
    print('actual stutter',phases[0]['result']['records'][3]['allowed'],'seconds',out['seconds'],flush=True)


if __name__=='__main__': main()
