import hashlib,itertools,json,random
from collections import defaultdict,deque
from pathlib import Path

P=Path(__file__).resolve().parent; R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
WINDOWS=[('H1','E2',39,'E2',74,32),('H2','E4',57,'E5',58,33),
         ('H3','E4',68,'W4',71,34),('H4','E4',68,'E5',69,30),
         ('W1shift30','W1',33,'W1',63,33)]

def gate(rows,period,windows):
    parent={}; edges=defaultdict(list)
    def root(x):
        parent.setdefault(x,x)
        while parent[x]!=x:x=parent[x]
        return x
    for name,a,x,b,y,n in windows:
        for k in range(n):
            u=((x+k)%period,rows[a][x+k]);v=((y+k)%period,rows[b][y+k])
            parent[root(u)]=root(v)
            evidence=dict(window=name,left=[a,x+k],right=[b,y+k])
            edges[u].append((v,evidence));edges[v].append((u,evidence))
    groups=defaultdict(list)
    for node in parent:groups[root(node)].append(node)
    for nodes in groups.values():
        byphase={}
        for node in sorted(nodes):
            phase,c=node
            if phase in byphase and byphase[phase]!=node:
                start=byphase[phase];todo=deque([start]);previous={start:None}
                while node not in previous:
                    u=todo.popleft()
                    for v,e in edges[u]:
                        if v not in previous:previous[v]=(u,e);todo.append(v)
                path=[];at=node
                while previous[at] is not None:
                    u,e=previous[at];path.append(dict(source=list(u),target=list(at),equation=e));at=u
                return dict(status='CONTRADICTION',same_phase=phase,symbols=[start[1],c],path=list(reversed(path)))
            byphase[phase]=node
    return dict(status='PARTIAL_DECODER_COMPATIBLE',classes=[list(map(list,sorted(g))) for g in sorted(groups.values(),key=lambda g:min(g))],input_alphabet_upper_bound=len(groups))

def suite(rows):
    return [dict(period=d,primary=gate(rows,d,WINDOWS[:3]),all_five=gate(rows,d,WINDOWS)) for d in range(1,17)]

def toy():
    nodes=list(itertools.product(range(2),repeat=2));pairs=list(itertools.combinations(range(4),2));checked=0
    for mask in range(64):
        edges=[e for i,e in enumerate(pairs) if mask>>i&1]
        parent=list(range(4))
        def root(x):
            while parent[x]!=x:x=parent[x]
            return x
        for a,b in edges:parent[root(a)]=root(b)
        okay=all(root(a)!=root(b) for a,b in [(0,1),(2,3)])
        oracle=any(colors[0]!=colors[1] and colors[2]!=colors[3] and all(colors[a]==colors[b] for a,b in edges) for colors in itertools.product(range(4),repeat=4))
        assert okay==oracle;checked+=1
    return checked

def main():
    cp=R/'data/corpus.json';raw=cp.read_bytes();assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    rows=json.loads(raw)['full'];assert set(rows)==set(NAMES) and sum(map(len,rows.values()))==1036
    toy_cases=toy()
    # Positive plants enforce exactly the declared word equations on positions.
    positions=[(name,i) for name in NAMES for i in range(len(rows[name]))];parent={x:x for x in positions}
    def root(x):
        while parent[x]!=x:x=parent[x]
        return x
    for _,a,x,b,y,n in WINDOWS:
        for k in range(n):parent[root((a,x+k))]=root((b,y+k))
    plants=[]
    for d in [2,3,5,7,11,16]:
        for size in [37,63,83]:
            seed=263000+d*100+size;rng=random.Random(seed);colors={x:rng.randrange(size) for x in sorted({root(x) for x in positions})}
            plain={name:[colors[root((name,i))] for i in range(len(rows[name]))] for name in NAMES}
            key=[]
            for _ in range(d):
                perm=list(range(83));rng.shuffle(perm);key.append(perm)
            codes={name:[key[i%d][p] for i,p in enumerate(plain[name])] for name in NAMES}
            tests=suite(codes);assert tests[d-1]['all_five']['status']=='PARTIAL_DECODER_COMPATIBLE'
            plants.append(dict(period=d,input_alphabet=size,seed=seed,key=key,plaintext=plain,ciphertext=codes,tests=tests))
    actual=suite(rows);perm=list(range(83));random.Random(263001).shuffle(perm)
    renamed=suite({name:[perm[c] for c in row] for name,row in rows.items()})
    assert [[r[k]['status'] for k in ['primary','all_five']] for r in actual]==[[r[k]['status'] for k in ['primary','all_five']] for r in renamed]
    result=dict(corpus_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),coordinate_system='zero-based header-inclusive half-open; phase=raw_position mod period',windows=WINDOWS,toy_cases=toy_cases,plants=plants,actual=actual,renaming=perm,renamed=renamed)
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(toy_cases=toy_cases,positive_plants=len(plants),actual=[dict(period=x['period'],primary=x['primary']['status'],all_five=x['all_five']['status']) for x in actual])))
if __name__=='__main__':main()
