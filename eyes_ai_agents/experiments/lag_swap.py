from lag_small_check import *
import lag_small as m
pt,st,ac=audit(key)
H=set(key['H']);O=set(key['ordinary']);x,y=key['override']
_,_,piece,_,_=m.makeplan(set(map(tuple,key['cuts'])))
def pos(v):return piece[m.root[v]]
a,b=('E2',38),('E2',73)
ja,ta=pos(a);jb,tb=pos(b)
A,B,L,M=[st['E2',i]for i in [38,73,39,74]]
T=[M[L.index(i)]for i in I]
assert T[61]==77 and A[y]==3 and B[y]==77
def index(v,h):
    j,t=pos(v)
    if j==ja:
        i=(h+t-ta)%83
        return B.index(T[{3:61,61:40,40:3}.get(A[i],A[i])]),(ta-t)%83
    assert j==jb
    return (h+t-tb)%83,(tb-t)%83
def domains():
    opts=[set(I)for _ in I]
    def demand(v,h,S):
        if pos(v)[0]not in (ja,jb):return
        idx,delta=index(v,h)
        opts[idx]&={(i-delta)%83 for i in S}
    for v,u in ac.items():
        k,i=v;h=pt[k][i]
        allowed=O.copy() if u in O else {h}
        if i+1<len(pt[k]) and pt[k][i+1]==y:
            if h==x:allowed={x}
            else:allowed.discard(x)

        demand(v,h,allowed)
        if u not in O:
            w=m.step(v)
            demand(w,st[w].index(D[k][i]),set(I)-H)
    return opts
def match(opts):
    seen={}
    def add(i,taken):
        for j in sorted(opts[i]):
            if j in taken:continue
            taken.add(j)
            if j not in seen or add(seen[j],taken):seen[j]=i;return True
        return False
    if all(add(i,set())for i in sorted(I,key=lambda i:len(opts[i]))):
        return [list(seen.keys())[list(seen.values()).index(i)]for i in I]
def build(loc):
    tr={}
    for v,d in st.items():
        if pos(v)[0]not in (ja,jb):tr[v]=d;continue
        row=[None]*83
        for i,c in enumerate(d):
            q,t=index(v,i);row[(loc[q]+t)%83]=c
        assert sorted(row)==I
        tr[v]=row
    rows={}
    for v,u in ac.items():
        p=[tr[m.step(v)].index(c)for c in tr[v]]
        if u in O:assert p==key['rows'][str(u)]
        assert rows.setdefault(u,p)==p
    return dict(key,rows=rows)
def one():
    z=6
    g=[st['E2',34][st['W1',29].index(i)] for i in I]
    tr=st.copy()
    for v,d in st.items():
        j,t=pos(v)
        if j==jb:
            p=(z+tb-t)%83;q=(B.index(T[3])+tb-t)%83
            tr[v]=d[:];tr[v][p],tr[v][q]=d[q],d[p]
    tr[a]=[T.index(c)for c in tr[b]]
    tr[a][z],tr[a][y]=tr[a][y],tr[a][z]
    tr['W1',33]=[g.index(c)for c in tr[a]]
    opts=[set(I)for _ in I]
    for k,i,j,J in [('E2',26,37,I),('W1',26,32,g)]:
        for t in range(i-1,j+1):
            allowed=(set(I)-H) if t<i else {z} if t==j else O
            opts[J[D[k][t]]]&={(s+max(0,t-i)+37-j)%83 for s in allowed}
    loc=match(opts);assert loc
    for k,i,j,J in [('E2',26,37,I),('W1',26,32,g)]:
        for t in range(i,j+1):
            tr[k,t]=[J.index(loc.index((s+t-i+37-j)%83))for s in I]
    rows={};prev={}
    for v,u in ac.items():
        k,i=v
        h=tr[v].index(D[k][i])
        code=-1 if (prev.get(k),h)==(z,y) else h
        prev[k]=h
        p=[tr[m.step(v)].index(c)for c in tr[v]]
        if h in O:assert p==key['rows'][str(h)]
        assert p[h]not in H,(v,h,p[h])
        assert rows.setdefault(code,p)==p
    return dict(key,override=[z,y],rows=rows,cuts=sorted(set(map(tuple,key['cuts']))-{('W1',28)}|{('E2',37)}))
def check(q,size):
    t,s,actions=audit(q,True)
    P=q['rows'][-1];Q=q['rows'][y]
    delta=[Q.index(P[i])for i in I]
    moved=[i for i in I if delta[i]!=i]
    assert len(moved)==size
    deck=s['E2',38]
    Cmap={deck[i]:deck[delta[i]] for i in moved}
    assert Cmap==({3:61,61:3}if size==2 else {3:40,40:61,61:3})
    if size==2:assert set(moved)==set(q['override'])
    def prod(i):
        d=I
        for j in range(i,i+3):
            p=q['rows'][actions['W1',j]]
            d=[p[h] for h in d]
        return d
    assert (prod(30)==prod(60))==(size==3)
    assert all(t['W1'][i]!=t['W1'][i+30]for i in [32])
    def R(u,i,v,j):return [s[v,j][s[u,i].index(c)] for c in I]
    G=R('W1',33,'E2',38);F=R('W1',63,'E2',73)
    S=R('W1',34,'W1',64);S0=R('W1',33,'W1',63)
    T1=R('E2',39,'E2',74)
    assert (G[21],G[25],F[23],S[21],S0[25],T1[61])==(40,3,77,64,23,77)
    assert all(T1[G[c]]==F[S[c]]for c in I)
    assert (S0[21]!=64)==(size==3)
    return dict(key=q,slots=moved,card_motion=Cmap,S0_21=S0[21],nonrotations=sum(u not in O for u in actions.values()))
if __name__=='__main__':
    file=Path(__file__)
    names=['lag_swap.py','lag_small.py','lag_small_check.py','lag_small.json','lag_pair.py','branch_min.py','branch_phase.py','rotation_common_compare.json']
    res=dict(coordinates='raw zero-based header-inclusive [1,end)',swap=check(one(),2),cycle=check(build(match(domains())),3),
        hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in [C]+[file.with_name(n)for n in names]})
    for n in ('swap','cycle'):
        r=res[n];r['key_sha256']=hashlib.sha256(json.dumps(r['key'],sort_keys=True).encode()).hexdigest()
    file.with_suffix('.json').write_text(json.dumps(res,indent=1))
