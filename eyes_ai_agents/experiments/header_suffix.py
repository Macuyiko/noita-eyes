"""Compute per-card suffix validity. Every update uses a shared class variable."""
from header_tree_paths import P as PRIOR,C,expand,Path,hashlib,random,json
from pysat.solvers import Cadical195
from pysat.card import CardEnc
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__)
def trial(rows,g,H,pin=None,cap=30000):
    a,b=expand(*g);ends=[h for h in range(83) if a[h]!=b[h]]
    cells=[i for i in range(83) if H>>i&1]
    with Cadical195() as s:
        add=s.add_clause
        top=84;add([1])
        def new():
            nonlocal top
            top+=1;return top
        def amo(options):
            nonlocal top
            add(options)
            if len(options)>1:
                enc=CardEnc.atmost(options,1,top_id=top)
                top=enc.nv;s.append_formula(enc.clauses)
        for h in cells:
            if a[h] in cells:add([h+2])
            if b[h] in cells:add([-h-2])
        bits={}
        steps=[]
        for row in rows:
            key=();r=[]
            for x in row:
                key=key+(x,)
                if key not in bits:bits[key]=new()
                r.append(bits[key])
            steps.append(r)
        # When initial update bits agree, the subsequent common body prefix uses the same switches.
        for i,row in enumerate(rows):
            for j in range(i):
                w=steps[i][0];z=steps[j][0]
                for t in range(1,min(len(row),len(rows[j]))):
                    if row[t]!=rows[j][t]:break
                    x,y=steps[i][t],steps[j][t]
                    for u,v in [(w,z),(-w,-z)]:
                        add([u,v,x,-y]);add([u,v,-x,y])
        def meet(x,y):
            if x==-1 or y==-1 or x==-y:return -1
            if x==1 or x==y:return y
            if y==1:return x
            z=new();add([-z,x]);add([-z,y]);return z
        def mux(k,x,y):
            if x==y:return x
            if x==1 and y==-1:return -k
            if x==-1 and y==1:return k
            z=new()
            if x!=1:add([-z,k,x])
            if y!=1:add([-z,-k,y])
            return z
        def read(k,h,y):
            if not H>>h&1 or y==-1:return -1
            z=new()
            if y!=1:add([-z,y])
            add([-z,k,-2-h]);add([-z,-k,h+2])
            return z
        root={}
        for c in range(83):
            valid=[1]*83
            for row,ks in zip(rows,steps):
                if c not in row:continue
                live=[1]*83
                for t in range(len(row)-1-row[::-1].index(c),-1,-1):
                    hit=row[t]==c;k=ks[t]
                    curr=live[1:]+[1]
                    for h in ends:
                        x=live[a[h]];y=live[b[h]]
                        if hit:
                            if H>>a[h]&1:x=-1
                            if H>>b[h]&1:y=-1
                        curr[h]=mux(k,x,y)
                    if hit:curr=[read(k,h,y) for h,y in enumerate(curr)]
                    live=curr
                valid=[meet(x,y) for x,y in zip(valid,live)]
            opts=[]
            for h,u in enumerate(valid):
                if u==-1:continue
                v=new();root[h,c]=v
                opts.append(v)
                if u!=1:add([-v,u])
            amo(opts)
        for h in range(83):amo([root[h,c] for c in range(83) if (h,c) in root])
        pins=[]
        if pin:
            deck,f=pin
            pins=[root[h,c] for h,c in enumerate(deck)]+[2+h if f[h] else -2-h for h in cells]
        s.conf_budget(cap)
        ok=s.solve_limited(assumptions=pins)
        result=dict(status=str(ok),stats=s.accum_stats(),size=top)
        if ok:
            model=set(s.get_model())
            deck=[next(c for c in range(83) if root.get((i,c)) in model) for i in range(83)]
            flags=[i+2 in model for i in range(83)]
            assert all((a,b)[flags[h]][h] not in cells for h in cells)
            for row in rows:
                d=deck[:]
                for c in row:
                    h=d.index(c);assert h in cells
                    old=d[:]
                    for x,y in enumerate((a,b)[flags[h]]):d[y]=old[x]
            result['key']=deck,flags
            result['key_hash']=hashlib.sha256(bytes(deck+flags+list(a)+list(b)+cells)).hexdigest()
        if pin:assert ok
        return result
def run(job):
    j,r=job
    _,g,H,*_=r
    rows=list(json.loads(C.read_bytes())['full'].values())
    rng=random.Random(21270+j)
    a,b=expand(*g)
    heads=[x for x in range(83) if H>>x&1]
    flags=[rng.choice([k for k,m in enumerate((a,b)) if m[x] not in heads]) if x in heads else 0 for x in range(83)]
    deck=rng.sample(range(83),83)
    fake=[];trie={}
    for row in rows:
        key=();d=deck[:];out=[]
        for c in row:
            key=key+(c,)
            h=trie.setdefault(key,rng.choice(heads))
            out.append(d[h]);prev=d[:]
            for x,y in enumerate((a,b)[flags[h]]):d[y]=prev[x]
        fake.append(out)
    planted=trial(fake,g,H,(deck,flags))
    v=trial(rows,g,H)
    print(j,v['status'],v['stats']['conflicts'],v['size'],flush=True)
    return dict(job=r,plant=planted['key_hash'],actual=v)
if __name__=='__main__':
    old=PRIOR.with_suffix('.json')
    jobs=[r['record'] for r in json.loads(old.read_bytes())['records']]
    with ProcessPoolExecutor(4) as pool:
        out=list(pool.map(run,enumerate(jobs)))
    P.with_suffix('.json').write_text(json.dumps(dict(records=out,seed=21270,frame='all nine raw0 zero based header inclusive, exposed',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in [C,P,old,P.with_name('seeded_row_pair_classes.py')]})))
