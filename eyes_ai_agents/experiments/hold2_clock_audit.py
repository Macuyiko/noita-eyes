from hold2_clock import *
src=Path(__file__)
def sha(b):return hashlib.sha256(b).hexdigest()
def control(a,b,i):
    rng=random.Random(225100+i)
    deck=rng.sample(range(83),83)
    heads=[0]+rng.sample(range(1,82),36)
    shifts=[a,b]+rng.choices([a,b],k=35)
    tables=[];reads=[];words=[];rows={}
    for l in range(2):
        word=[0]+rng.choices(range(37),k=10)
        if l:
            word[1]=words[0][1]
            word[2:8]=rng.sample(words[0][2:8],6)
            word[8]=words[0][8]
        words.append(word)
        t=[];r=[None];d=deck[:];p=0
        for h in word:
            t.append(p);s=(p+heads[h])%82
            r.append(d[s]);d[s],d[82]=d[82],d[s];p=(p+shifts[h])%82
        tables.append(t);rows[l]=r
    tokens2=trace(rows)
    location={c:i for i,c in enumerate(deck[:82])}
    location[deck[82]]=0
    for (l,t),v in tokens2.items():
        assert location[v]==(tables[l][t-1]+heads[words[l][t-1]])%82
    def gap(t):return (tables[1][t]-tables[0][t])%82
    assert gap(2)==gap(9)
    assert (gap(2)==gap(10))==(shifts[words[0][9]]==shifts[words[1][9]])
    return sha(bytes(deck+heads+shifts+sum(words,[])))
def audit(p,r):
    a,b=p;d=(b-a)%82
    keep=decode(r)
    counts=Counter()
    for x,y,z in G:
        u,v,f=(30*a+d*x)%82,(35*a+d*y)%82,(5*a+d*z)%82
        A={0,f,u,(f+v)%82}
        B=A|{(3*f-u+v)%82}
        m=0
        if len(A|{(f-u)%82,(2*f-u)%82,(2*f-u+v)%82})==len(A|{(r+u)%82 for r in A})==7 and len(B)==5:
            m=sum(7<<(3*(j+1)) for j in (-1,0,1) if -5<=z-j<=10 and (v+d*j)%82 not in B)
        assert keep.get((x,y,z),(0,0))[0]==m
        if not m:continue
        counts['same' if m&56==m else 'different' if not m&56 else 'either']+=1
        # Independently propagate the last passing (j,k) across the actual tie graph.
        j,k=divmod(m.bit_length()-1,3);j-=1;k-=1
        X={47:0,62:keep[x,y,z][1]}
        def put(t,v):
            assert X.setdefault(t,v%82)==v%82
        def add(i,t):
            for token,step in zip(tt(i),(0,f,u,f+v)):put(token,X[t]+step)
        add(40,47);add(42,62)
        put(54,X[6]-u);add(51,54)
        put(21,X[40]-f+d*j)
        westgap=X[47]-X[57]
        put(34,X[37]-westgap)
        put(72,X[56]+westgap+d*k)
        put(44,X[72]-f-v);add(41,44)
        put(0,X[44]-u);add(44,0)
        assert len(set(X.values()))==len(X)==20
        assert ((X[2]-X[0]-f+d*j)%82==0)==(j==0)
        assert ((X[72]-X[56]-westgap)%82==0)==(k==0)
        assert not k or (X[40]-X[23]-westgap-d*k)%82
    return dict(pair=p,counts=counts,remain=len(keep),domains=[sorted({u[i]for u in keep}) for i in range(3)])
if __name__=='__main__':
    data=src.with_name('hold2_clock.bin').read_bytes()
    size=2*len(G)
    assert len(data)==size*len(pairs)
    rows=[audit(p,data[i*size:(i+1)*size])for i,p in enumerate(pairs)]
    tests=[control(*p,i)for i,p in enumerate(pairs)]
    totals=sum((r['counts']for r in rows),Counter())
    print(totals,sum(totals.values()),len(G)*83)
    print([sum(len(r['domains'][i])for r in rows)for i in range(3)])
    paths=[C,file]+[src.with_name(n)for n in ('hold2_walk.py','hold2_pack.json','hold_class.py','branch_phase.py','branch_min.py')]+list(src.parent.glob('hold2_clock*'))
    paths=[p for p in paths if p!=src.with_suffix('.json')]
    out=dict(scope='Raw zero-based header-inclusive [1,end), common reset, exposed, weak ties, 20-slot projection',rows=rows,controls=tests,totals=totals,hashes={v.name:sha(v.read_bytes())for v in paths})
    src.with_suffix('.json').write_text(json.dumps(out,indent=2))
