"""Finite pair quotient and exact local intersection-count propagation."""
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WINDOWS=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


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


def quotient(maps,total):
    pairs=list(itertools.combinations(range(total),2)); index={p:i for i,p in enumerate(pairs)}
    parent=list(range(len(pairs)))
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for m in maps:
        for x,y in itertools.combinations(sorted(m),2):
            a,b=index[x,y],index[tuple(sorted((m[x],m[y])))]; a,b=find(a),find(b)
            if a!=b: parent[max(a,b)]=min(a,b)
    groups={}
    for i,p in enumerate(pairs): groups.setdefault(find(i),[]).append(list(p))
    classes=list(groups.values()); rows=[{} for _ in range(total)]
    for c,group in enumerate(classes):
        for x,y in group:
            rows[x][c]=rows[x].get(c,0)+1; rows[y][c]=rows[y].get(c,0)+1
    return classes,rows


def count_filter(row,domains,caps):
    """Generalized arc consistency for ONE vertex's weighted 3-colour count."""
    width=caps[2]+1; size=(caps[0]+1)*width; full=(1<<size)-1
    lowmasks={w:sum(1<<(a*width+b) for a in range(caps[0]+1) for b in range(width-w)) if w<width else 0 for _,w in row}
    highmasks={w:sum(1<<(a*width+b) for a in range(caps[0]+1) for b in range(w,width)) if w<width else 0 for _,w in row}
    def forward(states,w,value):
        if value==0: return (states<<(w*width))&full
        if value==1: return states
        return ((states&lowmasks[w])<<w)&full
    def backward(states,w,value):
        if value==0: return states>>(w*width)
        if value==1: return states
        return (states&highmasks[w])>>w
    prefix=[1]
    for c,w in row:
        combined=0
        for value in domains[c]: combined|=forward(prefix[-1],w,value)
        prefix.append(combined)
    target=1<<(caps[0]*width+caps[2])
    if not prefix[-1]&target: return None
    suffix=[0]*(len(row)+1); suffix[-1]=target
    for j in reversed(range(len(row))):
        c,w=row[j]
        for value in domains[c]: suffix[j]|=backward(suffix[j+1],w,value)
    return {c:[v for v in domains[c] if forward(prefix[j],w,v)&suffix[j+1]] for j,(c,w) in enumerate(row)}


def propagate(maps,n,budget=180):
    started=time.monotonic(); total=math.comb(n,3); classes,rows=quotient(maps,total)
    caps=[math.comb(3,j)*math.comb(n-3,3-j) if n-3>=3-j else 0 for j in range(3)]
    domains=[[v for v in range(3) if caps[v]>0] for _ in classes]; trace=[]; rounds=0; status='LOCAL_COUNTS_SURVIVE'
    while True:
        changed=False; rounds+=1
        for vertex,row in enumerate(rows):
            if time.monotonic()-started>=budget:
                status='UNKNOWN_BUDGET'; break
            filtered=count_filter(sorted(row.items()),domains,caps)
            if filtered is None:
                trace.append({'vertex':vertex,'contradiction':True}); status='COUNT_CONTRADICTION'; break
            for c,new in filtered.items():
                if new!=domains[c]:
                    trace.append({'vertex':vertex,'class':c,'before':domains[c],'after':new})
                    domains[c]=new; changed=True
        if status!='LOCAL_COUNTS_SURVIVE' or not changed: break
    max_degree=[max(row.get(c,0) for row in rows) for c in range(len(classes))]
    return {'status':status,'seconds':time.monotonic()-started,'budget':budget,'n':n,'capacities':caps,
            'classes':classes,'domains':domains,'trace':trace,'rounds':rounds,
            'class_size_histogram':{str(k):sum(len(g)==k for g in classes) for k in sorted(set(map(len,classes)))},
            'maximum_class_degree':max(max_degree),'fixed_classes':sum(len(d)==1 for d in domains)}


def check_chart(result,masks):
    for group,domain in zip(result['classes'],result['domains']):
        values={(masks[x]&masks[y]).bit_count() for x,y in group}
        assert len(values)==1 and next(iter(values)) in domain
    assert result['status']=='LOCAL_COUNTS_SURVIVE'


def signature(p):
    unseen=set(range(len(p))); lengths=[]; marked=0
    while unseen:
        x=min(unseen); cycle=[]
        while x not in cycle: cycle.append(x); x=p[x]
        unseen.difference_update(cycle); lengths.append(len(cycle))
        if 0 in cycle: marked=len(cycle)
    return sorted(lengths),marked


def partitions(total,minimum=1):
    if not total: yield []
    for first in range(minimum,total+1):
        for rest in partitions(total-first,first): yield [first]+rest


def small_oracle():
    triples=list(itertools.combinations(range(5),3)); masks=[sum(1<<x for x in t) for t in triples]
    genuine={}
    for perm in itertools.permutations(range(5)):
        p=[triples.index(tuple(sorted(perm[x] for x in t))) for t in triples]
        genuine[json.dumps(signature(p))]=p
    cases=[]
    for part in partitions(10):
        for marked in sorted(set(part)):
            lengths=[marked]+part[:]; lengths.remove(marked) # place the marked cycle first
            # The removal above removes the first element; explicitly reorder below.
            rest=part[:]; rest.remove(marked); lengths=[marked]+rest
            p=[]; offset=0
            for length in lengths:
                p.extend(list(range(offset+1,offset+length))+[offset]); offset+=length
            expected=json.dumps(signature(p)) in genuine
            out=propagate([dict(enumerate(p))],5)
            assert out['status']!='UNKNOWN_BUDGET'
            if expected: assert out['status']=='LOCAL_COUNTS_SURVIVE'
            cases.append({'permutation':p,'has_complete_chart':expected,'result':out})
    for p in genuine.values():
        check_chart(propagate([dict(enumerate(p))],5),masks)
    return cases


def main():
    started=time.monotonic(); paths=[ROOT/'data/corpus.json',ROOT/'experiments/moving_triple_blank/sources.json',HERE/'PLAN.md',Path(__file__)]
    hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths}
    small=small_oracle(); (HERE/'small.json').write_text(json.dumps(small,indent=2)+'\n')
    corpus=json.loads(paths[0].read_text())['full']; assert sum(map(len,corpus.values()))==1036
    sources=json.loads(paths[1].read_text()); actual_maps=maps_from_rows(corpus)
    # Calibration fixtures depend only on the already-exposed domain sizes.
    sizes=list(map(len,actual_maps)); masks=[sum(1<<x for x in t) for t in itertools.combinations(range(9),3)]
    rng=random.Random(722); fixtures=[]
    for j in range(16):
        chart=[masks[0]]+rng.sample(masks[1:],83); inverse={mask:i for i,mask in enumerate(chart)}; maps=[]; actions=[]
        for size in sizes:
            perm=rng.sample(range(9),9); actions.append(perm)
            maps.append({x:inverse[sum(1<<perm[c] for c in range(9) if chart[x]>>c&1)] for x in sorted(rng.sample(range(84),size))})
        result=propagate(maps,9); check_chart(result,chart)
        fixtures.append({'chart':chart,'actions':actions,'maps':maps,'result':result})
    (HERE/'fixtures.json').write_text(json.dumps(fixtures,indent=2)+'\n')
    phases=[]
    for name,rows in [('actual',corpus)]+[(f'source_{j}',s['panels']) for j,s in enumerate(sources)]:
        maps=maps_from_rows(rows); result=propagate(maps,9)
        if name!='actual':
            source=sources[int(name[-1])]; chart=[masks[0]]+[masks[source['initial_board'].index(c)] for c in range(83)]; check_chart(result,chart)
        phases.append({'name':name,'maps':maps,'result':result})
        print(name,result['status'],'classes',len(result['classes']),'fixed',result['fixed_classes'],'deductions',len(result['trace']),'seconds',result['seconds'],flush=True)
    negative_map={i:(i+1)%84 for i in range(84)}
    negative={'maps':[negative_map],'result':propagate([negative_map],9)}
    hashes.update({str((HERE/name).relative_to(ROOT)).replace('\\','/'):sha(HERE/name) for name in ('small.json','fixtures.json')})
    assert all(sha(ROOT/path)==digest for path,digest in hashes.items())
    out={'complete':True,'hashes':hashes,'phases':phases,'negative':negative,'seconds':time.monotonic()-started}
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')
    print('small',len(small),'negative',negative['result']['status'],'seconds',out['seconds'],flush=True)


if __name__=='__main__': main()
