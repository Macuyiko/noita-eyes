from phrase_fold import *
import collections
Q=Path(__file__)
def flattened(D,W):
    return {(k,i):D[k][i] for k,w in W.items()for i in range(1,len(w)+1)}
def solve(W,ct,n,skip):
    # Partial disjoint sets: link two deck slots only when required by observations.
    parent={};arcs={};place={};pending=[]
    def find(a):
        if a not in parent:
            parent[a]=a;arcs[a]={};place[a]={a[0]:a[1]}
        while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
        return a
    def merge(a,b):
        a,b=find(a),find(b)
        if a==b:return
        if len(place[a])<len(place[b]):a,b=b,a
        assert place[a].keys().isdisjoint(place[b])
        parent[b]=a;place[a].update(place[b]);del place[b]
        for x,y in arcs.pop(b).items():
            if x in arcs[a]:pending.append((y,arcs[a][x]))
            else:arcs[a][x]=y
    # Group time by identical input prefixes. A site has a unique prefix parent.
    children=collections.defaultdict(dict);prefix={():0};ids={};symbol={}
    for k,w in W.items():
        for i,h in enumerate(w,1):
            a=prefix[w[:i-1]];b=prefix.setdefault(w[:i],len(prefix))
            children[a][h]=b;children[b][~h]=a;ids[k,i]=a
            if (k,i) in skip:continue
            u=(a,ct[k,i]);pending.append((u,symbol.setdefault(h,u)))
    # Even absent observations at an intermediate time, any overlapping paths
    # of identical actions transfer equalities. Expand along merged classes only.
    while pending:
        a,b=pending.pop()
        if find(a)==find(b):continue
        for v in (a,b):
            r=find(v)
            if not arcs[r]:
                for label,u in children[v[0]].items():arcs[r][label]=(u,v[1])
        merge(a,b)
    calls={}
    for k,i in skip:
        h=W[k][i-1]
        if h in symbol:
            row=place[find(symbol[h])]
            if ids[k,i] in row:calls[k,i]=row[ids[k,i]]
    return calls
def simple(W,ct,target):
    k,i=target;h=W[k][i-1];votes=set()
    for (l,j),v in ct.items():
        if target==(l,j) or h!=W[l][j-1]:continue
        if W[k][:i]==W[l][:j]:votes.add(v)
        for step in (1,-1):
            a,b=i+step,j+step
            while (k,a) in ct and (l,b) in ct and W[k][a-1]==W[l][b-1]:
                if (l,b)!=target and ct[l,b]==v:votes.add(ct[k,a])
                a+=step;b+=step
    return votes
def test(W,ct,n):
    counts=collections.Counter();pred={};extra=[]
    for target in ct:
        a=simple(W,ct,target)
        r=solve(W,ct,n,{target})
        assert not a or a=={ct[target]} and r=={target:ct[target]}
        if r:
            assert r[target]==ct[target]
            pred[str(target)]=r[target]
            if not a:extra.append(target)
        counts[target[0],bool(a),bool(r)]+=1
    return dict(counts={str(k):v for k,v in counts.items()},pred=pred,extra=extra)
if __name__=='__main__':
    rng=random.Random(2214);checks=[]
    for trial in range(12):
        n=13;start=rng.sample(range(n),n);R=[rng.sample(range(n),n) for _ in range(6)]
        W={k:tuple(rng.choices(range(6),k=10))for k in range(3)};ct={}
        for k,w in W.items():
            state=start[:]
            for i,h in enumerate(w,1):
                ct[k,i]=state[h];state=[state[x] for x in R[h]]
        checks.append((hashlib.sha256(json.dumps([start,R,W]).encode()).hexdigest(),len(test(W,ct,n)['pred'])))
    out=[]
    for e in [None,16]:
        W=words(e);ct=flattened(D,W)
        a=test(W,ct,83);print(e,a['counts'],a['extra'])
        out.append(a)
    Q.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest()for f in [Q,P,C]},coordinates='raw body 1..end, W1 E2 then add E1',checks=checks,results=out))+'\n')
