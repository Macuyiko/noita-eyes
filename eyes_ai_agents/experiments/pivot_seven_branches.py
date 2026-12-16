"""Extend compatible raw0:3 opening bindings across the shared branches."""
from functools import lru_cache
from itertools import combinations,product
import hashlib
import json
from pivot_seven_openings import HERE,ROOT,SHAPES,START,action,signature

def fit(edges,n,rows,cap=None):
    @lru_cache(None)
    def opts(st):return dict(action(st,e) for e in edges)
    nodes=0
    node_limit=cap
    def read(label,states,chart,spare,headers):
        common=set.intersection(*(set(opts(d)) for d in set(states)))
        if label in chart:
            codes=[chart[label]] if chart[label] is None or chart[label] in common else []
        else:
            codes=sorted(common-headers-set(chart.values()))
            if spare:codes.append(None)
        for code in codes:
            new=chart if label in chart else {**chart,label:code}
            yield (states if code is None else tuple(opts(st)[code] for st in states),
                   new,spare-int(code is None and label not in chart))
    def follow(tasks,states,chart,spare,headers,finish):
        nonlocal nodes
        nodes+=1
        if node_limit and nodes>node_limit:raise TimeoutError(nodes)
        if not tasks:return finish(states,chart,spare)
        ids,label=tasks[0]
        for seq,new,cap in read(label,tuple(states[i] for i in ids),chart,spare,headers):
            after=list(states)
            for i,st in zip(ids,seq):after[i]=st
            result=follow(tasks[1:],after,new,cap,headers,finish)
            if result is not None:return result
        return None
    for selected in combinations(edges,n):
        labels,changed=zip(*(action(START,e) for e in selected))
        headers=set(labels)
        states=changed+(START,)*(9-n)
        for ds,c1,k1 in read(66,states,{},n-4,headers):
            for dt,c2,k2 in read(5,ds,c1,k1,headers):
                for first in combinations(range(9),3):
                    # Auxiliary header names can be exchanged.
                    ids=[i for i in first if i>=n]
                    if ids!=list(range(n,n+len(ids))):continue
                    second=tuple(i for i in range(9) if i not in first)
                    order=first+second
                    tasks=[]
                    for t in range(3,min(6,len(rows[0]))):
                        for group,idx in [(first,0),(second,3)]:
                            c=rows[idx][t]
                            tasks.append((group,c))
                    def finish(states,chart,spare):
                        if len(rows[0])<=6:return chart,order
                        tried=set()
                        for w2 in second:
                            for w3 in second:
                                if w2==w3:continue
                                remaining=tuple(i for i in second if i not in (w2,w3))
                                sig=states[w2],states[w3],tuple(sorted(states[i] for i in remaining))
                                if sig in tried:continue
                                tried.add(sig)
                                tail=[]
                                for t in range(6,len(rows[0])):
                                    for members,index in [(first,0),((w2,),3),((w3,),5),(remaining,4)]:
                                        tail.append((members,rows[index][t]))
                                final_order=first+(w2,remaining[0],w3)+remaining[1:]
                                r=follow(tail,states,chart,spare,headers,lambda st,ch,aux:(ch,final_order))
                                if r is not None:return r
                        return None
                    result=follow(tasks,dt,c2,k2,headers,finish)
                    if result is not None:
                        result,order=result
                        return dict(nodes=nodes,header_edges=[selected[i] if i<n else None for i in order],chart=result)
    return dict(nodes=nodes)


def main():
    src=ROOT/'data/corpus.json'
    raw=json.loads(src.read_bytes())['full']
    assert sum(map(len,raw.values()))==1036
    rows=list(raw.values())
    assert all(r[1:6]==rows[0][1:6] for r in rows[:3]) and all(r[1:6]==rows[3][1:6] for r in rows[3:])
    reps={}
    for shape in SHAPES:
        for mask in product(range(2),repeat=7):
            edges=tuple(e[::-1] if flip else e for e,flip in zip(shape,mask))
            reps.setdefault(signature(edges),edges)
    results=[]
    for edges in reps.values():
        group={}
        for n in (7,6,5,4):
            r=fit(edges,n,[v[:6] for v in rows])
            if 'chart' in r:
                for row,h in zip(rows,r['header_edges']):
                    st=action(START,h)[1] if h else START
                    for c in row[1:6]:
                        out=r['chart'][c]
                        if out is not None:st=dict(action(st,e) for e in edges)[out]
                assert len({x for x in r['chart'].values() if x is not None})==sum(x is not None for x in r['chart'].values())
            group[n]=r
        results.append(dict(edges=edges,cases=group))
    print({n:sum('chart' in r['cases'][n] for r in results) for n in (7,6,5,4)})
    paths=[src,HERE/'pivot_seven_openings.py',HERE/'pivot_seven_branches.py']
    out=dict(results=results,coords='all nine raw[0,6); exposed, common reset, static aux, no word ties',
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/'pivot_seven_branches.json').write_text(json.dumps(out))

if __name__=='__main__':main()
