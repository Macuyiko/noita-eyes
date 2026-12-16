import hashlib
import itertools
import json
from pathlib import Path
import random
from collections import Counter

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
W=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def sign(p):return sum(p[i]>p[j] for i in range(9) for j in range(i+1,9))%2
def act(p,s):
    if s>=81:return s
    a,b=divmod(s,9)
    return 9*p[b]+p[a] if sign(p) else 9*p[a]+p[b]


def bits(rows,normal):
    result=0
    for j,(a,s,b,t,l) in enumerate(W):result|=(sum(c in normal for c in rows[a][:s]+rows[b][:t])%2)<<j
    return result


def extend(main,ps,normal_extra):
    # main maps actual eye-label names to ordered off-diagonal object slots.
    q=dict(main);moved=next(a for a in range(9) if ps[1][a]!=a)
    q[14]=81;q[48]=82;q[50]=10*moved;q[71]=10*ps[1][moved]
    unused=sorted(set(range(83))-set(q.values()))
    remaining=sorted(set(range(83))-set(q));normslots=[s for s in unused if s<81 and s//9!=s%9]
    diagslots=[s for s in unused if s<81 and s//9==s%9]
    assert len(normslots)==4 and len(diagslots)==7 and len(normal_extra)==4
    for c,s in zip(sorted(normal_extra),normslots):q[c]=s
    for c,s in zip([c for c in remaining if c not in normal_extra],diagslots):q[c]=s
    assert sorted(q)==list(range(83)) and sorted(q.values())==list(range(83));return [q[c] for c in range(83)]


def main():
    assert not (HERE/'result.json').exists();raw=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];rows=[raw[p] for p in NAMES]
    assert sum(map(len,rows))==1036
    maps=[dict(zip(rows[a][s:s+l],rows[b][t:t+l])) for a,s,b,t,l in W]
    graph={c:set() for c in range(83)}
    for m in maps:
        for x,y in m.items():graph[x].add(y);graph[y].add(x)
    comps=[];todo=set(graph)
    while todo:
        comp={min(todo)};queue=list(comp)
        for x in queue:
            for y in graph[x]-comp:comp.add(y);queue.append(y)
        todo-=comp;comps.append(sorted(comp))
    labels=max(comps,key=len);assert len(labels)==68
    outside=[[[x,y] for x,y in m.items() if x not in labels] for m in maps]
    assert outside==[[],[[50,71]],[],[[14,14],[48,48]]]
    assert any(x!=y for x,y in maps[1].items() if x in labels)
    assert set(rows[2][40:75])<=set(labels)
    free=sorted(set(range(83))-set(labels)-{14,48,50,71});assert len(free)==11
    counts=Counter();choices={}
    for extra in itertools.combinations(free,4):
        mask=bits(rows,set(labels)|set(extra));counts[mask]+=1;choices.setdefault(mask,list(extra))
    assert sum(counts.values())==330 and all(mask in counts for mask in (1,3,5,7))
    rng=random.Random(743);pairs=[9*a+b for a,b in itertools.permutations(range(9),2)];fixtures=[]
    stutters=[[0,1,2,3,4,5,7,8,6],[0,1,2,3,5,6,7,8,4]]
    for mask,kind,rep in itertools.product((1,3,5,7),range(2),range(8)):
        ps=[]
        for j in range(3):
            while True:
                p=rng.sample(range(9),9)
                if sign(p)==(mask>>j&1) and (j!=1 or p!=list(range(9))):break
            ps.append(p)
        ps.append(stutters[kind]);main=dict(zip(labels,rng.sample(pairs,68)));inverse={s:c for c,s in main.items()}
        synthetic=[{c:inverse[act(p,s)] for c,s in main.items() if act(p,s) in inverse} for p in ps]
        q=extend(main,ps,set(choices[mask]));normal={c for c,s in enumerate(q) if s<81 and s//9!=s%9}
        assert bits(rows,normal)==mask
        for j,(m,p) in enumerate(zip(synthetic,ps)):
            fullmap=dict(m);fullmap.update(dict(outside[j]))
            assert all(act(p,q[c])==q[d] for c,d in fullmap.items())
        fixtures.append(dict(mask=mask,stutter_type=kind,rep=rep,main=main,actions=ps,synthetic_maps=synthetic,full_chart=q,
                             normal_extra=choices[mask],chart_sha256=digest(q)))
    paths=[ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__),ROOT/'experiments/parity_twisted_pairs/result.json',ROOT/'experiments/full_twisted_prefix/result.json']
    out=dict(hashes={str(p.relative_to(ROOT)):sha(p) for p in paths},labels=labels,outside=outside,free_labels=free,
             classifier_counts=dict(counts),classifier_witnesses=choices,fixtures=fixtures,
             coordinates='zero-based header-inclusive half-open',scope='Constructive satisfiability equivalence, not UNSAT proof or physical/key recovery')
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print('classifier counts',dict(sorted(counts.items())));print('64 abstract extension fixtures PASS')


if __name__=='__main__':main()
