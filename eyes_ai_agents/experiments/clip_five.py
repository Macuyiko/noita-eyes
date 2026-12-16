from fresh_inputs import *
A=Path(__file__)
data=json.loads(C.read_bytes())['full']
es=policies(data)[1]
def distance(a,b):return abs((a-b+41)%83-41)
def clock(s,q,t):return (s*t+q[t%5])%83
def schedules():
    # D_i=origin(i+3)-origin(i). Compare repeat occurrences.
    pairs=defaultdict(set)
    for (a,i),(b,j),tag,_ in es:
        if tag=='H3':pairs[data[a][i],data[b][j]].add(i%5)
    close={tuple(sorted(v)) for v in pairs.values() if len(v)==2}
    assert {(0,3),(0,4),(1,3),(2,3)}<=close
    for a,d,b,c in itertools.product(range(-2,3),repeat=4):
        r=(0,a+b,a+c,a,d)
        if any(distance(r[i],r[j])>2 for i,j in close):continue
        for s in range(83):
            D=[(3*s-sum(r)*50+x)%83 for x in r]
            if any(distance(D[i]+D[j],25*s)>4 for i in [0,4] for j in [2,4]):continue
            q=[0]*5
            for i in [0,3,1,4]:q[(i+3)%5]=(q[i]+D[i]-3*s)%83
            assert all((clock(s,q,i+3)-clock(s,q,i))%83==D[i] for i in range(5))
            yield s,tuple(q)
def graph(data,es):
    adj=defaultdict(list)
    for (a,i),(b,j),*_ in es:
        x,y=data[a][i],data[b][j]
        adj[x].append((y,i,j));adj[y].append((x,j,i))
    left=set(adj)
    while left:
        order=[min(left)]
        for x in order:
            for y,_,_ in adj[x]:
                if y not in order:order.append(y)
        left-=set(order)
        yield order,[[(order.index(y),i,j) for y,i,j in adj[x] if order.index(y)<k] for k,x in enumerate(order)]
def shapes(g,s,q):
    order,links=g
    opts=[[ (u,(clock(s,q,i)-clock(s,q,j))%83) for u,i,j in row] for row in links]
    def visit(p):
        if len(p)==len(order):yield p;return
        l=opts[len(p)]
        u,d=l[0]
        for x in ((p[u]+d+a)%83 for a in (-1,0,1)):
            if x not in p and all(distance(x,p[b]+v)<=1 for b,v in l[1:]):yield from visit(p+(x,))
    return visit((0,))
if __name__=='__main__':
    gs=sorted(graph(data,es),key=lambda x:-len(x[0]))
    print([x[0] for x in gs])
    cases=list(schedules());print(len(cases),len(set(cases)))
    count=Counter();ok=[]
    for s,q in cases:
        for i,g in enumerate(gs):
            if next(shapes(g,s,q),None) is None:count[i]+=1;break
        else:ok.append((s,q))
    print(count,len(ok),Counter(s for s,q in ok))
    print([(len(list(shapes(g,*ok[0])))) for g in gs])
    A.with_suffix('.json').write_text(json.dumps(ok))
