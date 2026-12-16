import collections,hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()
H=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34)]

def positions(rows):return [(n,t) for n,row in rows.items() for t in range(len(row))]

def identities(rows,which,entry):
    index={cell:i for i,cell in enumerate(positions(rows))};out=[]
    for h in which:
        a,s,b,t,length=H[h-1]
        for j in range(entry,length):out.append((index[a,s+j],index[b,t+j],f'H{h}'))
    return out

def inspect(rows,edges):
    pos=positions(rows);parent=list(range(len(pos)));adj=collections.defaultdict(list)
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def join(a,b,kind):
        x,y=find(a),find(b);parent[max(x,y)]=min(x,y);adj[a].append((b,kind));adj[b].append((a,kind))
    for a,b,kind in edges:join(a,b,kind)
    known={};active=[]
    for at,(n,t) in enumerate(pos):
        if t==0:continue
        active.append(at);edge=tuple(rows[n][t-1:t+1])
        if edge in known:join(known[edge],at,'EDGE')
        else:known[edge]=at
    forward={};backward={}
    for at in active:
        n,t=pos[at];a,b=rows[n][t-1:t+1];root=find(at)
        kind=None;before=None
        if (root,a) in forward:
            old=forward[root,a];on,ot=pos[old]
            if rows[on][ot]!=b:kind='FUNCTION';before=old
        if kind is None and (root,b) in backward:
            old=backward[root,b];on,ot=pos[old]
            if rows[on][ot-1]!=a:kind='INVERSE';before=old
        if kind:
            q=collections.deque([before]);prev={before:None}
            while at not in prev:
                x=q.popleft()
                for j,k in adj[x]:
                    if j not in prev:prev[j]=(x,k);q.append(j)
            path=[];j=at
            while prev[j] is not None:
                i,k=prev[j];path.append([i,j,k]);j=i
            return dict(status='REJECT',kind=kind,conflict=[before,at],path=list(reversed(path)))
        forward[root,a]=at;backward[root,b]=at
    return dict(status='NO_PARTIAL_CONTRADICTION',input_classes=len({find(i) for i in active}),distinct_edges=len(known),class_representatives=[find(i) if pos[i][1]>0 else -1 for i in range(len(pos))])

def tiny():
    out=[]
    for n in (2,3):
        for a,b,c,d in itertools.product(range(n),repeat=4):
            oracle=any(p[a]==b and p[c]==d for p in itertools.permutations(range(n)))
            necessary=(a!=c or b==d) and (b!=d or a==c);assert oracle==necessary
            out.append([n,a,b,c,d,oracle])
    assert len(out)==97;return out

def fixture(shape,index):
    pos=positions(shape);parent=list(range(len(pos)))
    def find(x):
        while x!=parent[x]:x=parent[x]
        return x
    for a,b,_ in identities(shape,[1,2,3],0):
        x,y=find(a),find(b);parent[max(x,y)]=min(x,y)
    code=[-1 if t==0 else find(i)%37 for i,(_,t) in enumerate(pos)];seed=366001+index;rng=random.Random(seed);L=rng.sample(range(83),83);Rr=rng.sample(range(83),83);inverse=[L.index(i) for i in range(83)];raw={};at=0
    for name,row in shape.items():
        values=[rng.randrange(83)]
        for char in code[at+1:at+len(row)]:values.append(inverse[(Rr[values[-1]]+char)%83])
        raw[name]=values;at+=len(row)
    for entry in (0,1):assert inspect(raw,identities(raw,[1,2,3],entry))['status']=='NO_PARTIAL_CONTRADICTION'
    key=dict(L=L,R=Rr);return dict(seed=seed,key=key,key_sha256=sha(canonical(key)),raw=raw,input_codes=code)

def main():
    path=R/'data/corpus.json';corpus=json.loads(path.read_bytes());shape={n:corpus['full'][n] for n in corpus['names']};assert sum(map(len,shape.values()))==1036
    examples=tiny();fixtures=[fixture(shape,i) for i in range(8)];actual=[]
    for entry in (0,1):
        for which in ([1],[2],[3],[1,2,3]):
            answer=inspect(shape,identities(shape,which,entry));actual.append(dict(entry=entry,hypotheses=which,answer=answer));print(entry,which,answer['status'],answer.get('kind'),flush=True)
    controls=[]
    for i in range(16):
        seed=366501+i;pi=random.Random(seed).sample(range(83),83);raw={n:[pi[c] for c in row] for n,row in shape.items()}
        for item in actual:assert inspect(raw,identities(raw,item['hypotheses'],item['entry']))==item['answer']
        controls.append(dict(seed=seed,permutation=pi))
    result=dict(corpus_sha256=sha(path.read_bytes()),names=corpus['names'],hypotheses=H,tiny=examples,fixtures=fixtures,actual=actual,controls=controls,hashes={p.name:sha(p.read_bytes()) for p in [P/'PLAN.md',P/'run.py']})
    (P/'result.json').write_bytes(canonical(result)+b'\n')

if __name__=='__main__':main()
