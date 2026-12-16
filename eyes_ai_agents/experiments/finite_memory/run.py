import collections,hashlib,itertools,json,random,time
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()
H=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34)]

class DSU:
    def __init__(self,n):self.p=list(range(n))
    def find(self,x):
        while x!=self.p[x]:self.p[x]=self.p[self.p[x]];x=self.p[x]
        return x
    def join(self,x,y):
        x=self.find(x);y=self.find(y)
        if x!=y:self.p[max(x,y)]=min(x,y)

def cells(rows):
    positions=[];index={}
    for name,row in rows.items():
        for t in range(len(row)):index[name,t]=len(positions);positions.append((name,t))
    return positions,index

def constraints(rows,indices,entry):
    _,index=cells(rows);edges=[]
    for hi in indices:
        a,s,b,t,length=H[hi]
        for j in range(entry,length):edges.append((index[a,s+j],index[b,t+j],f'H{hi+1}'))
    return edges

def analyze(rows,m,edges):
    positions,index=cells(rows);d=DSU(len(positions));graph=collections.defaultdict(list);known={};active=[]
    def add(a,b,kind):
        d.join(a,b);graph[a].append((b,kind));graph[b].append((a,kind))
    for a,b,kind in edges:
        assert positions[a][1]>=m and positions[b][1]>=m;add(a,b,kind)
    for name,row in rows.items():
        for t in range(m,len(row)):
            at=index[name,t];active.append(at);word=tuple(row[t-m:t+1])
            if word in known:add(known[word],at,'GRAM')
            else:known[word]=at
    outputs={};context_groups=collections.defaultdict(list)
    for at in active:
        name,t=positions[at];context=tuple(rows[name][t-m:t]);c=rows[name][t];root=d.find(at);key=context,root
        if key in outputs and rows[positions[outputs[key]][0]][positions[outputs[key]][1]]!=c:
            start=outputs[key];queue=collections.deque([start]);parent={start:None}
            while at not in parent:
                x=queue.popleft()
                for y,kind in graph[x]:
                    if y not in parent:parent[y]=(x,kind);queue.append(y)
            path=[];x=at
            while parent[x] is not None:
                before,kind=parent[x];path.append([before,x,kind]);x=before
            return dict(memory=m,status='REJECT',conflict=[start,at],path=list(reversed(path)))
        outputs[key]=at;context_groups[context].append(at)
    conflict=collections.defaultdict(set)
    for group in context_groups.values():
        for a,b in itertools.combinations(group,2):
            x=d.find(a);y=d.find(b)
            if x!=y:conflict[x].add(y);conflict[y].add(x)
    roots={d.find(at) for at in active};colors={}
    for root in sorted(roots,key=lambda v:(-len(conflict[v]),v)):
        unavailable={colors[v] for v in conflict[root] if v in colors};color=0
        while color in unavailable:color+=1
        colors[root]=color
    mapping=[colors[d.find(i)] if i in set(active) else -1 for i in range(len(positions))]
    return dict(memory=m,status='PARTIAL_TABLES',alphabet_upper_bound=max(colors.values(),default=-1)+1,mapping=mapping,classes=len(roots))

def tiny():
    cases=[]
    for length in range(1,4):
        for left in itertools.product(range(2),repeat=length):
            for right in itertools.product(range(2),repeat=length):
                for m in (0,1):
                    rows={'a':list(left),'b':list(right)};_,index=cells(rows);edges=[(index['a',t],index['b',t],'PAIR') for t in range(m,length)]
                    answer=analyze(rows,m,edges);contexts=list(itertools.product(range(2),repeat=m));oracle=False
                    for bits in itertools.product(range(2),repeat=len(contexts)):
                        table=dict(zip(contexts,bits));decoded=[]
                        for row in (left,right):decoded.append([row[t]^table[tuple(row[t-m:t])] for t in range(m,length)])
                        oracle|=decoded[0]==decoded[1]
                    assert (answer['status']!='REJECT')==oracle
                    if oracle:assert answer['alphabet_upper_bound']<=2
                    cases.append(dict(length=length,left=left,right=right,m=m,sat=oracle))
    assert len(cases)==168;return cases

def fixture(shape,m,seed):
    pos,index=cells(shape);d=DSU(len(pos))
    for a,b,_ in constraints(shape,range(3),0):d.join(a,b)
    plaintext={name:[None if t<m else d.find(index[name,t])%37 for t in range(len(row))] for name,row in shape.items()}
    rng=random.Random(seed);tables={};raw={}
    for name,row in shape.items():
        out=[]
        for _ in range(m):out.append(rng.choice([c for c in range(83) if not out or c!=out[-1]]))
        for char in plaintext[name][m:]:
            context=tuple(out[-m:])
            if context not in tables:tables[context]=rng.sample([c for c in range(83) if c!=out[-1]],37)
            out.append(tables[context][char])
        raw[name]=out;assert all(a!=b for a,b in zip(out,out[1:]))
    for entry in (0,1):assert analyze(raw,m,constraints(raw,range(3),entry))['status']=='PARTIAL_TABLES'
    key=[[list(c),table] for c,table in tables.items()]
    return dict(memory=m,seed=seed,raw=raw,plaintext=plaintext,key=key,key_sha256=sha(canonical(key)))

def hidden():
    def encrypt(word):
        bit=0;raw=[]
        for a in word:raw.append(a^bit);bit^=int(a>=2)
        return raw
    left=[1,0,2];right=[2,1,2];assert encrypt(left)==[1,0,2] and encrypt(right)==[2,0,3]
    return dict(left_input=left,right_input=right,left_raw=encrypt(left),right_raw=encrypt(right),same_final_input=2,previous_output=0)

def main():
    start=time.monotonic();path=R/'data/corpus.json';corpus=json.loads(path.read_bytes());shape={n:corpus['full'][n] for n in corpus['names']};assert sum(map(len,shape.values()))==1036
    examples=tiny();fixtures=[fixture(shape,m,365001+100*m+i) for m in (1,2,4,8) for i in (0,1)];boundary=hidden()
    # All recovery/physical checks above precede the target hierarchy below.
    records=[]
    for entry in (0,1):
        for indices in [(0,),(1,),(2,),(0,1,2)]:
            edges=constraints(shape,indices,entry);answers=[analyze(shape,m,edges) for m in range(33)]
            records.append(dict(entry=entry,hypotheses=[i+1 for i in indices],decisions=answers));print(entry,indices,[(x['memory'],x['status'],x.get('alphabet_upper_bound')) for x in answers[:9]],flush=True)
    controls=[]
    for i in range(16):
        pi=random.Random(365501+i).sample(range(83),83);raw={n:[pi[c] for c in row] for n,row in shape.items()}
        for record in records:
            edges=constraints(raw,[h-1 for h in record['hypotheses']],record['entry'])
            for m,expected in enumerate(record['decisions']):assert analyze(raw,m,edges)==expected
        controls.append(dict(seed=365501+i,permutation=pi))
    result=dict(corpus_sha256=sha(path.read_bytes()),coordinates='raw zero-based header-inclusive half-open; certificates use explicitly flattened corpus order',names=corpus['names'],hypotheses=H,tiny=examples,fixtures=fixtures,hidden_boundary=boundary,actual=records,controls=controls,seconds=time.monotonic()-start,
      hashes={str(p.relative_to(R)).replace('\\','/'):sha(p.read_bytes()) for p in [P/'PLAN.md',P/'run.py']})
    (P/'result.json').write_bytes(canonical(result)+b'\n');print('DONE',result['seconds'],flush=True)

if __name__=='__main__':main()
