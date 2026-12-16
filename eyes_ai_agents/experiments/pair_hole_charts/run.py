import hashlib
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
WINDOWS=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34),(0,33,1,33,17)]
PAIRS=list(itertools.combinations(range(13),2));HEADS=list(itertools.combinations(range(1,13),2))


def objhash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def maps(rows):
    result=[]
    for a,s,b,t,n in WINDOWS:
        edges=[(rows[a][s+i],rows[b][t+i]) for i in range(1,n)];m=dict(edges)
        assert all(m[x]==y for x,y in edges) and len(set(m.values()))==len(m)
        result.append(m)
    return result


def auxiliary_sets(operations):
    graph={x:set() for x in range(83)}
    for op in operations:
        for x,y in op.items():
            graph[x].add(y);graph[y].add(x)
    components=[];remaining=set(graph)
    while remaining:
        seen={min(remaining)};pending=list(seen)
        while pending:
            x=pending.pop()
            for y in graph[x]-seen:
                seen.add(y);pending.append(y)
        remaining-=seen
        if len(seen)<=5:
            components.append(sorted(seen))
    choices=[]
    def collect(i,selected):
        if len(selected)==5:
            choices.append(sorted(selected));return
        if i==len(components):
            return
        collect(i+1,selected)
        if len(selected)+len(components[i])<=5:
            collect(i+1,selected+components[i])
    collect(0,[])
    return sorted(choices)


def extend(edges,n):
    domains=[set(range(n)) for _ in range(n)]
    for (a,b),(x,y) in edges:
        domains[a]&={x,y};domains[b]&={x,y}
    owner={}
    def augment(v,seen):
        for w in sorted(domains[v]):
            if w in seen:
                continue
            seen.add(w)
            if w not in owner or augment(owner[w],seen):
                owner[w]=v;return True
        return False
    for v in sorted(range(n),key=lambda x:(len(domains[x]),x)):
        if not augment(v,set()):
            left={v};right=set();pending=[v]
            while pending:
                u=pending.pop()
                for w in domains[u]:
                    right.add(w)
                    if w in owner and owner[w] not in left:
                        left.add(owner[w]);pending.append(owner[w])
            assert len(right)<len(left)
            return dict(status='HALL_DEFICIT',vertices=sorted(left),images=sorted(right))
    permutation=[None]*n
    for w,v in owner.items():
        permutation[v]=w
    assert all({permutation[a],permutation[b]}==set(target) for (a,b),target in edges)
    return dict(status='PERMUTATION',permutation=permutation)


def chart(auxiliary,order):
    pairs=PAIRS if order=='lex' else sorted(PAIRS,key=lambda e:(e[1],e[0]))
    eyes=sorted(set(range(83))-set(auxiliary))
    return dict(zip(eyes,pairs))


def evaluate(operations):
    choices=auxiliary_sets(operations);records=[];survivors=[]
    for auxiliary in choices:
        for order in ('lex','colex'):
            if len(records)>=100000:
                return dict(status='UNKNOWN_CAP',auxiliary_sets=choices,records=records,survivors=survivors)
            labels=chart(auxiliary,order);answers=[]
            for j,op in enumerate(operations):
                edges=[(labels[x],labels[y]) for x,y in op.items() if x in labels]
                assert all((x in labels)==(y in labels) for x,y in op.items())
                answer=extend(edges,13);answers.append(answer)
                if answer['status']=='HALL_DEFICIT':
                    records.append(dict(auxiliary=auxiliary,order=order,failed_map=j,proof=answer))
                    break
            else:
                witness=dict(auxiliary=auxiliary,order=order,maps=answers)
                survivors.append(witness);records.append(dict(auxiliary=auxiliary,order=order,survived=True))
    return dict(status='ALL_REJECTED' if not survivors else 'VISIBLE_EMBEDDINGS',
                auxiliary_sets=choices,records=records,survivors=survivors)


def tiny():
    rng=random.Random(636900);pairs=list(itertools.combinations(range(4),2));results=[]
    for i in range(32):
        left=rng.sample(pairs,rng.randrange(1,7))
        if i<16:
            p=rng.sample(range(4),4);right=[tuple(sorted((p[a],p[b]))) for a,b in left]
        else:
            right=rng.sample(pairs,len(left))
        edges=list(zip(left,right));brute=[p for p in itertools.permutations(range(4))
            if all({p[a],p[b]}==set(target) for (a,b),target in edges)]
        answer=extend(edges,4);assert (answer['status']=='PERMUTATION')==bool(brute)
        results.append(dict(edges=edges,oracle_count=len(brute),answer=answer))
    return results


def source(seed,order,lengths):
    rng=random.Random(seed);auxiliary=sorted(rng.sample(range(83),5));labels=chart(auxiliary,order)
    eye={pair:x for x,pair in labels.items()};initial=rng.sample(range(13),13)
    positions=[(p,i) for p,n in enumerate(lengths) for i in range(n)];parent={x:x for x in positions}
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    for a,s,b,t,n in WINDOWS:
        for i in range(1,n):
            parent[root((a,s+i))]=root((b,t+i))
    codes={root(x):rng.randrange(71) for x in positions};rows=[];inputs=[]
    for p,n in enumerate(lengths):
        state=initial[:];row=[];ops=[]
        for t in range(n):
            code=codes[root((p,t))];ops.append(code)
            if code>=66:
                row.append(auxiliary[code-66])
            else:
                i,j=HEADS[code];row.append(eye[tuple(sorted((state[i],state[j])))])
                state[0],state[i],state[j]=state[i],state[j],state[0]
        rows.append(row);inputs.append(ops)
    return dict(seed=seed,order=order,auxiliary=auxiliary,rows=rows,
                source_sha256=objhash(rows),input_sha256=objhash(inputs),
                key_sha256=objhash(dict(initial=initial,auxiliary=auxiliary,order=order)))


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert len(full)==9 and sum(map(len,full.values()))==1036
    raw=[full[p] for p in NAMES];small=tiny();controls=[];target=None
    for i in range(4):
        generated=source(636000+i,'lex' if i%2==0 else 'colex',list(map(len,raw)))
        result=evaluate(maps(generated['rows']))
        assert result['status']=='VISIBLE_EMBEDDINGS'
        assert any(w['auxiliary']==generated['auxiliary'] and w['order']==generated['order'] for w in result['survivors'])
        controls.append(dict(source=generated,result=result))
        print('control',i,len(result['records']),len(result['survivors']),flush=True)
    target=evaluate(maps(raw))
    files=[ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__)]
    out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
             coordinates='zero-based header-inclusive half-open; window offsets1..n-1',
             full_corpus_symbols=1036,windows=WINDOWS,tiny=small,controls=controls,target=target)
    (HERE/'result.json').write_text(json.dumps(out,separators=(',',':'))+'\n',encoding='utf-8')
    print('target',target['status'],len(target['records']),len(target['survivors']),flush=True)


if __name__=='__main__':
    main()
