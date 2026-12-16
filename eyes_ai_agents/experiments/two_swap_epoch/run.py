from collections import defaultdict,deque
import hashlib,json,random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];P=83
BAD=[11,47,48]

def candidates():
    a,b,c=BAD
    yield {a:b,b:c,c:a}
    yield {a:c,c:b,b:a}
    for x in range(83):
        if x in BAD:continue
        for pair in [(a,b),(a,c),(b,c)]:
            z=next(y for y in BAD if y not in pair);u,v=pair
            yield {u:v,v:u,z:x,x:z}

def edges(rows):
    return dict(H3=[list(x) for x in dict.fromkeys(zip(rows['E4'][68:102],rows['W4'][71:105]))],
                H5=[list(x) for x in dict.fromkeys(zip(rows['W1'][29:57],rows['E2'][34:62]))])

def screen(maps,T,d,proof=True):
    inverse={v:k for k,v in T.items()};graph=defaultdict(list);ee=[]
    for name in ['H3','H5']:
        for i,(x,y) in enumerate(maps[name]):
            if name=='H3':x,y=inverse.get(x,x),inverse.get(y,y)
            delta=d if name=='H3' else 1;k=len(ee);ee.append([x,y,delta,name,i])
            graph[x].append((y,delta,k+1));graph[y].append((x,-delta,-k-1))
    val={};paths={}
    for root in sorted(graph):
        if root in val:continue
        val[root]=0;paths[root]=[];queue=deque([root]);values={0:root}
        while queue:
            x=queue.popleft()
            for y,step,edge in graph[x]:
                v=(val[x]+step)%P
                if y in val:
                    if val[y]!=v:return dict(kind='cycle',path=paths[x]+[edge]+[-e for e in reversed(paths[y])])
                elif v in values:
                    z=values[v]
                    return dict(kind='collision',labels=[z,y],path=paths[x]+[edge]+[-e for e in reversed(paths[z])])
                else:
                    val[y]=v;paths[y]=paths[x]+[edge];values[v]=y;queue.append(y)
    return None

def source(rows,seed,negative=False):
    rng=random.Random(seed);q=rng.sample(range(83),83);inv=[q.index(i) for i in range(83)]
    choices=list(candidates());idx=rng.randrange(len(choices));T=choices[idx];d=rng.randrange(1,83)
    base=edges(rows);out={}
    for name,pairs in base.items():
        domain=sorted({x for x,y in pairs})
        if negative:
            perm=rng.sample(range(83),83);out[name]=[[x,perm[x]] for x in domain]
        else:
            tr={v:k for k,v in T.items()}
            out[name]=[[x,T.get(inv[(q[tr.get(x,x)]+d)%83],inv[(q[tr.get(x,x)]+d)%83])] if name=='H3'
                       else [x,inv[(q[x]+1)%83]] for x in domain]
    return dict(seed=seed,maps=out,truth=None if negative else dict(q=q,T_index=idx,d=d))

def main():
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,corpus.values()))==1036
    cs=list(candidates());assert len(cs)==242
    cases=[dict(name='actual',maps=edges(corpus),truth=None)]
    cases += [dict(name=f'source{i}',**source(corpus,784000+i)) for i in range(4)]
    cases += [dict(name=f'control{i}',**source(corpus,784100+i,True)) for i in range(4)]
    for case in cases:
        rejects=[];survivors=[]
        for ti,T in enumerate(cs):
            for d in range(1,83):
                fail=screen(case['maps'],T,d)
                if fail:rejects.append([ti,d,fail])
                else:survivors.append([ti,d])
        case.update(rejections=rejects,survivors=survivors)
        if case['truth']:assert [case['truth']['T_index'],case['truth']['d']] in survivors
        print(case['name'],len(survivors),flush=True)
    paths=[ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__),ROOT/'experiments/progressive_nodouble/RESULTS.md']
    result=dict(hashes={str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        coordinates='zero-based/header-inclusive/half-open',bad_labels=BAD,candidates=cs,cases=cases)
    (HERE/'result.json').write_text(json.dumps(result,separators=(',',':'))+'\n')

if __name__=='__main__':main()
