"""Realize relative maps by ordinary left rotations and one distinct head per chunk end."""
from phrase_fold import *
import collections
Q=Path(__file__);F=P.with_name('phrase_path.json')
def gen(M,rng,lengths):
    W=words();n=83
    links=collections.defaultdict(list)
    def edge(a,b,k):
        f=M[k] if k else list(range(n));g=[f.index(x)for x in range(n)]
        links[a].append((b,f));links[b].append((a,g))
    for k,i,j,l,t,m in [('E1',1,25,'W1',1,None),('E1',34,59,'E1',62,'N'),('W1',29,50,'E1',29,'I'),('W1',61,80,'E1',59,'J'),('W1',91,103,'E1',87,'L'),('W1',51,57,'E1',51,'A'),('W1',81,87,'E1',79,'B'),('W1',1,25,'E2',1,None),('W1',25,29,'W1',57,'U'),('E2',25,34,'E2',62,'V'),('W1',29,57,'E2',34,'G'),('W1',61,87,'E2',71,'H'),('W1',34,61,'W1',64,'S'),('E2',39,71,'E2',74,'T'),('W1',91,103,'E2',106,'K')]:
        for u in range(j-i+1):edge((k,i+u),(l,t+u),m)
    heads={};chunks={}
    ordinary=list(range(0,34,2));H=set(ordinary);fill={}
    for k,w in W.items():
        i=1
        for c in dict(W1='AXBPRFXCPRFXD',E2='AYBPRFYCPRFYD',E1='AZBPUFTCPUFTD')[k]:
            for j,L in enumerate(lengths[c]):
                chunks[k,i]=(c,j,L)
                if (c,j) not in heads:
                    h=rng.choice(sorted(set(range(46,70))-H));heads[c,j]=h;H.add(h)
                    used=set();seq=[]
                    for t in range(L-1):
                        val=rng.choice([x for x in ordinary if x+t not in used and x not in seq[-1:]])
                        used.add(val+t);seq.append(val)
                    fill[c,j]=seq
                i+=L
        assert i==len(w)+1
    decks={};required=collections.defaultdict(set)
    for start in sorted(set(chunks)|{(k,len(D[k]))for k in W}):
        if start in decks:continue
        rel={start:list(range(n))};queue=[start]
        for x in queue:
            for y,f in links[x]:
                nxt=[f[c]for c in rel[x]]
                if y in rel:assert nxt==rel[y]
                else:rel[y]=nxt;queue.append(y)
        pin={};avoid=set()
        for k,i in queue:
            f=rel[k,i]
            if (k,i) in chunks:
                c,j,L=chunks[k,i]
                for t in range(L):
                    h=t+(heads[c,j] if t==L-1 else fill[c,j][t])
                    x=f.index(D[k][i+t])
                    if pin.setdefault(h,x)!=x:return
            if i>1:avoid.add(f.index(D[k][i-1]))
        if len(set(pin.values()))!=len(pin) or any(pin.get(h) in avoid for h in H):return
        free=sorted(set(range(n))-set(pin.values()));rng.shuffle(free)
        for h in H-set(pin):
            x=next(v for v in free if v not in avoid)
            pin[h]=x;free.remove(x)
        base=[pin[i] if i in pin else free.pop()for i in range(n)]
        for y in queue:decks[y]=[rel[y][x]for x in base]
    R={x:list(range(1,n))+[0] for x in ordinary}
    for (k,i),(c,j,L) in chunks.items():
        s=decks[k,i];s=s[L-1:]+s[:L-1]
        r=[s.index(x) for x in decks[k,i+L]]
        assert R.setdefault(heads[c,j],r)==r
    key=dict(fill={k:[fill[k,j] for j in range(len(v))] for k,v in lengths.items()},deck=decks['W1',1],rows=R,heads={k:[heads[k,j] for j in range(len(v))] for k,v in lengths.items()},lengths=lengths)
    return key
def replay(key):
    R=key['rows'];deck=key['deck'];out={}
    assert sorted(deck)==list(range(83))
    for h,r in R.items():assert sorted(r)==list(range(83)) and r.index(h) not in R
    for k in ('W1','E2','E1'):
        tape=[];ct=[];st=deck[:]
        for c in dict(W1='AXBPRFXCPRFXD',E2='AYBPRFYCPRFYD',E1='AZBPUFTCPUFTD')[k]:
            for seq,h in zip(key['fill'][c],key['heads'][c]):tape.extend(seq+[h])
        for h in tape:
            ct.append(st[h]);st=[st[x]for x in R[h]]
        assert ct==D[k][1:]
        st=deck[:];back=[]
        for x in D[k][1:]:
            h=st.index(x);back.append(h);st=[st[y]for y in R[h]]
        assert back==tape
        out[k]=back
    return out
if __name__=='__main__':
    M=json.loads(F.read_bytes())['maps'];rng=random.Random(2213)
    lengths=dict(A=[11,13],X=[1,3],Y=[1,8],B=[1,4],P=[11,5],R=[1],F=[6],Z=[1,3],T=[1,1],U=[1],C=[1,2],D=[12])
    res=[]
    for t in range(100):
        key=gen(M,rng,lengths)
        if key:
            tape=replay(key);assert not any(a==b for v in tape.values() for a,b in zip(v,v[1:]))
            res.append(dict(key=key,tape=tape,digest=hashlib.sha256(json.dumps(key).encode()).hexdigest()))

    print(len(res))
    Q.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest()for f in [C,Q,P,F]},seed=2213,coordinates='raw W1 E2 E1 body start 1 to end',results=res))+'\n')



