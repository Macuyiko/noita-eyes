from four_binary_tail import *
P=Path(__file__)
def tape(v):
    heads={}
    for k,z in v['roots'].items():
        for i in range(25,len(data[k])):
            h=z.index(data[k][i])
            heads[k,i]=h
            z=z[1:]+z[:1] if h else [z[i] for i in v['perm']]
    return heads
def propagate(rows,heads,initial=(),extra=()):
    rank={};inv={};edges=[];perm={};rev={}
    def put(s,c,h):
        assert rank.setdefault((s,c),h)==h and inv.setdefault((s,h),c)==c
    for c,h in initial:put(0,c,h)
    for i,j in extra:
        assert perm.setdefault(i,j)==j and rev.setdefault(j,i)==i
    for k in ('W1','E2'):
        s=0;lo=25
        for t in range(25,len(rows[k])):
            h=heads[k,t]
            put(s,rows[k][t],(h+t-lo)%83)
            if h==0:
                edges.append((s,(k,t),t-lo))
                s=(k,t);lo=t+1
    while True:
        n=len(rank)+len(perm)
        for u,v,dt in edges:
            for c in range(83):
                a=rank.get((u,c));b=rank.get((v,c))
                if a!=None:a=(a-dt)%83
                if a!=None and b!=None:assert perm.setdefault(b,a)==a and rev.setdefault(a,b)==b
                elif b in perm:put(u,c,(perm[b]+dt)%83)
                elif a in rev:put(v,c,rev[a])
        if n==len(rank)+len(perm):return {c:h for (s,c),h in rank.items() if s==0},perm
keyfile=P.with_name('four_binary_tail_join.json')
v=next(x for x in json.load(open(keyfile)) if 'perm' in x)
heads=tape(v)
H=set(heads.values())
def tryit(initial=(),extra=()):
    try:return propagate(data,heads,initial,extra)
    except AssertionError:return None
def legal(h,hset):
    return h in hset or (h-1 not in hset and (h+1)%83 not in hset and len(hset)<37)
if __name__=='__main__':
    for c in [80,82,40,63,1,49]:
        print(c,[i for i in range(83) if tryit([(c,i)])])
    print('trigger26',tryit([(82,1)]))
