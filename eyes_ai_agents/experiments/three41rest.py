from three41 import pack,C,expand,ct,tempfile,Path,json,hashlib,random,match
from pysat.solvers import Cadical195
from pysat.card import CardEnc
from collections import defaultdict, Counter
from concurrent.futures import ProcessPoolExecutor
dll=ct.CDLL(str(Path(tempfile.gettempdir())/'eyes_three41dom.dll'))
P=Path(__file__)
def domains(g,buf,H):
    out=(ct.c_uint64*166)()
    dll.dom(bytes(sum(map(tuple,g),())),buf,out,(ct.c_uint64*2)(H,H>>64))
    return [out[2*i]+(out[2*i+1]<<64) for i in range(83)]
def build(s,rows,g,ds):
    a,b=expand(*g)
    add=s.add_clause
    top=166
    def var():
        nonlocal top
        top+=1
        return top
    root={}
    for c in range(83):
        union=0
        for d in ds: union|=d[c]
        for h in range(83):
            if union>>h&1:root[h,c]=var()
    for i in (0,1):
        for h in range(83):
            opts=[x for k,x in root.items() if k[i]==h]
            add(opts)
            if len(opts)>1:
                enc=CardEnc.atmost(opts,1,top_id=top)
                top=enc.nv;s.append_formula(enc.clauses)
    for i in range(83):
        add([-1-i,84+i,-1-a[i]])
        add([-1-i,-84-i,-1-b[i]])
    starts=[0,g[2][0],sum(g[2][:2])]
    ends=[x-1 for x in starts[1:]+[83]]
    tree={():list(range(83))}
    memo=dict(root)
    src={}
    def at(token,c):
        if token<83:return root.get((token,c))
        if (token,c) in memo:return memo[token,c]
        v,x,y=src[token]
        l=at(x,c);r=at(y,c)
        if l==r:z=l
        else:
            z=var()
            for u,lit in [(v,l),(-v,r)]:
                if lit:
                    add([u,-lit,z]);add([u,lit,-z])
                else:add([u,-z])
        memo[token,c]=z
        return z
    for row in rows:
        key=()
        for c in row:
            prev=key;key=key+(c,)
            if key in tree:continue
            state=tree[prev]
            bit=var()
            opts=[]
            for h,tok in enumerate(state):
                x=at(tok,c)
                if x:
                    add([-x,h+1]);add([-x,84+h,-bit]);add([-x,-84-h,bit])
                    opts.append(x)
            add(opts)
            new=[0]*83
            for i,j in enumerate(a):new[j]=state[i]
            for j in starts:
                t=83+len(src);src[t]=bit,new[j],state[b.index(j)]
                new[j]=t
            tree[key]=new
    return root
def solve(job):
    idx,g,hs,rows,cap,plant=job
    buf=pack(rows)
    ds=[domains(g,buf,h) for h in hs]
    with Cadical195() as s:
        root=build(s,rows,g,ds)
        res=[]
        for H,d in zip(hs,ds):
            pins=[i+1 if H>>i&1 else -i-1 for i in range(83)]
            pins.extend(-v for (i,c),v in root.items() if not (d[c]>>i&1))
            if plant:
                deck,flags=plant
                pins.extend(root[h,c] for h,c in enumerate(deck))
                pins.extend(i+84 if f else -84-i for i,f in enumerate(flags))
            s.conf_budget(cap)
            ok=s.solve_limited(assumptions=pins)
            res.append(str(ok))
            if ok:
                model=set(s.get_model())
                deck=[next(c for c in range(83) if root.get((h,c)) in model) for h in range(83)]
                a,b=expand(*g)
                flags=[84+h in model for h in range(83)]
                for row in rows:
                    st=deck[:]
                    for c in row:
                        h=st.index(c)
                        assert H>>h&1
                        m=b if flags[h] else a
                        assert not H>>m[h]&1
                        old=st[:]
                        for x,y in enumerate(m):st[y]=old[x]
                res[-1]=[deck,flags]
    return idx,g,hs,res
def main():
    old=P.with_name('three41.json')
    data=json.loads(old.read_bytes())
    rows=list(json.loads(C.read_bytes())['full'].values())
    order=data['order']
    ctrl=[r[:1]+sum((r[1+16*j:17+16*j] for j in order),[])+r[97:] for r in rows]
    jobs=[];plants=[]
    rng=random.Random(2123)
    for i,co in enumerate(data['cohorts']):
        rs=[r[i%2:] for r in (rows if i<2 else ctrl)]
        groups=defaultdict(list)
        for p,q,w,h in co['live']:
            if q!=[2,0,1]:groups[tuple(map(tuple,(p,q,w)))].append(h)
        for j,(g,hs) in enumerate(groups.items()):
            jobs.append((i,g,hs,rs,3500,None))
            if j%100==0:
                H=hs[0]
                assert match(rs,0,*g,H)==83
                a,b=expand(*g)
                heads=[x for x in range(83) if H>>x&1]
                flags=[rng.choice([k for k,m in enumerate((a,b)) if m[x] not in heads]) if x in heads else 0 for x in range(83)]
                deck=rng.sample(range(83),83)
                fake=[]
                for row in rs:
                    st=deck[:];out=[]
                    for x in rng.choices(heads,k=len(row)):
                        out.append(st[x]);oldst=st[:]
                        for u,v in enumerate((a,b)[flags[x]]):st[v]=oldst[u]
                    fake.append(out)
                plants.append((-1,g,[H],fake,3500,(deck,flags)))
    rng.shuffle(jobs);jobs.sort(key=lambda t:-len(t[2]))
    res=[];counts=Counter()
    stream=P.with_suffix('.jsonl').open('w')
    with ProcessPoolExecutor(12) as pool:
        for i,g,hs,vs in pool.map(solve,plants+jobs):
            if i<0:assert type(vs[0])==list
            for v in vs:counts[i,str(v) if type(v)==str else 'SAT']+=1
            res.append((i,g,hs,vs));print(json.dumps(res[-1]),file=stream,flush=True)
            if len(res)%100==0:print(len(res),counts,flush=True)
    print(counts)
    hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in [P,old,C,P.with_name('three41dom.c'),P.with_name('three41.c'),P.with_name('three41.py'),P.with_name('seeded_row_pair_classes.py')]}
    P.with_suffix('.json').write_text(json.dumps(dict(hashes=hashes,cap=3500,cohorts=data['coordinates'],seed=2123,results=res)))
if __name__=='__main__':main()

