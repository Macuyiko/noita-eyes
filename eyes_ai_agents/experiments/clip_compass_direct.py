from clip_compass_rest import *
from functools import lru_cache
V=Path(__file__)
data=json.loads(C.read_bytes())['full']
def neighborhoods(e):
    return [e|{-x%83 for x in e},e,{-x%83 for x in e},e&{-x%83 for x in e}]
def observed(rows):
    lag={(x,y) for row in rows.values() for x,y in zip(row[1:],row[3:])}
    pairs={(x,y) for row in rows.values() for x,y in zip(row[1:],row[2:])}
    adj=[]
    for i in range(83):
        a={y for x,y in pairs if x==i};b={x for x,y in pairs if y==i}
        adj.append((a|b,a,b,a&b,{v for u,v in lag if u==i}|{u for u,v in lag if v==i}))
    return adj
def mask(s):return sum(1<<int(i) for i in s)
def rotate(v,j):return (v<<j|v>>(83-j))&((1<<83)-1)
def search(adj,P,S,budget):
    D={(s+a-b)%83 for s in S for a in P for b in P}-{0}
    if len(D)<max(len(a[0]) for a in adj):return 0
    shapes=neighborhoods(D)
    assert shapes[0]==shapes[3]==D
    for i in range(83):
        for j in range(i):
            if len(adj[i][0]|adj[j][0])>2*len(D):return 0
    # S=-S, reduce to undirected simple graph. Pair capacity is linear
    # in the overlap at a given displacement.
    lag=mask({(s+t+a-b)%83 for s in S for t in S for a in P for b in P})
    bit=mask(D);M=(1<<83)-1
    hist=defaultdict(int)
    for t in range(1,83):hist[(bit&rotate(bit,t)).bit_count()]|=1<<t
    if all(len(x[0])<=len(D) for x in adj):
        for i in range(83):
            for j in range(i):
                if not any(len(adj[i][0]&adj[j][0])<=k<=2*len(D)-len(adj[i][0]|adj[j][0]) and (j not in adj[i][0] or v&bit) for k,v in hist.items()):return 0
    @lru_cache(None)
    def domain(i,j):
        a=adj[i][0];b=adj[j][0]
        lo=len(a&b);hi=2*len(D)-len(a|b)
        return sum(v for n,v in hist.items() if lo<=n<=hi)&(bit if j in a else M)&(lag if j in adj[i][4] else M)
    count=0
    order=sorted(range(83),key=lambda i:-len(adj[i][0]))
    def visit(remaining):
        nonlocal count
        if not remaining:return True
        count+=1
        if count>budget:return None
        i=min(remaining,key=lambda k:remaining[k].bit_count())
        vals=remaining[i]
        while vals:
            q=vals&-vals;vals-=q;u=q.bit_length()-1
            rest={}
            for j,v in remaining.items():
                if j==i:continue
                h=v&rotate(domain(i,j),u)
                if not h:break
                rest[j]=h
            else:
                z=visit(rest)
                if z is not False:return z
        return False
    result=visit({x:1 if x==order[0] else M for x in order})
    return -1 if result is None else -2 if result else count
if __name__=='__main__':
    adj=observed(data);out=[];t=time.monotonic()
    for p in [2]+shapes():
        z=[search(adj,[0,1,p],[0,a,-a,16*a,-16*a],25000) for a in range(1,42)]
        out.append([p,z]);print(p,z.count(-1),max(z),round(time.monotonic()-t,1),flush=True)
    V.with_suffix('.json').write_text(json.dumps(out))

