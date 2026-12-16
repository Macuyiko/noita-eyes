import hashlib,itertools,json,random,sys
from pathlib import Path
import pysat,pysat.solvers,pysolvers
from model import frames,metadata
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()

def cycles(R):
    todo=set(range(len(R)));cs=[]
    while todo:
        c=[];p=min(todo)
        while p in todo:todo.remove(p);c.append(p);p=R[p]
        cs.append(c)
    return sorted(cs,key=lambda c:(len(c),c[0]))

def images(lengths,t,p):
    start=0
    for n in lengths:
        if p<start+n:return start+(p-start+t)%n
        start+=n

def tokens(row,u):
    own={x:x for x in range(83) if x!=u};top=u;ss=[]
    for j,c in enumerate(row):
        if j==0:
            if c!=u:own[u]=own.pop(c)
        else:x=own.pop(c);ss.append(x);own[top]=x
        top=c
    return ss

def inverse(ss,u,h):
    own={x:x for x in range(83) if x!=u};top=h;row=[h]
    if h!=u:own[u]=own.pop(h)
    for x in ss:
        c=next(c for c,y in own.items() if y==x);own.pop(c);own[top]=x;row.append(c);top=c
    return row

def physical(C,R,h,ss):
    D=C[:];p=D.index(h);D[0],D[p]=D[p],D[0];row=[h]
    for s in ss:
        row.append(D[s+1]);D[0],D[s+1]=D[s+1],D[0];old=D[1:]
        for p,q in enumerate(R):D[q+1]=old[p]
    return row

def oracle(job):
    return any(len({images(job['lengths'],t,q[x]) for t,x in job['events']})<=job['cap'] for q in itertools.permutations(range(job['m'])))

def canonicalize(lengths,q,S):
    starts=[];b=0
    for n in lengths:starts.append(b);b+=n
    h=[None]*len(q)
    for n in sorted(set(lengths)):
        old=[]
        for size,b in zip(lengths,starts):
            if size==n:
                x=min(x for x,p in enumerate(q) if b<=p<b+n);old.append((x,b,q[x]-b))
        for (_,b,j),dest in zip(sorted(old),[b for size,b in zip(lengths,starts) if size==n]):
            for k in range(n):h[b+k]=dest+(k-j)%n
    return h,[h[p] for p in q],sorted(h[p] for p in S)

def main():
    assert not (P/'inputs.json').exists();assert pysat.__version__=='1.9.dev17'
    (P/'jobs').mkdir(exist_ok=True);jobs={}
    def save(name,j):
        path=P/'jobs'/(name+'.json');path.write_text(json.dumps(j,indent=2)+'\n');jobs[name]=dict(path='jobs/'+path.name,sha256=sha(path))
    corpus=json.loads((ROOT/'data/corpus.json').read_text());lens=[len(corpus['full'][n]) for n in corpus['names']];assert sum(lens)==1036
    rng=random.Random(213800);tiny=[]
    for i in range(32):
        m=2+i%3;R=list(range(m));rng.shuffle(R);lengths=sorted(len(c) for c in cycles(R));cap=1+(i//3)%(m-1)
        if i%2==0:
            q=list(range(m));rng.shuffle(q);S=set(rng.sample(range(m),cap));ev=sorted({(t,x) for t in range(5) for x in range(m) if images(lengths,t,q[x]) in S and rng.randrange(2)})
        else:ev=[(t,x) for t in range(5) for x in range(m) if rng.randrange(3)==0]
        tiny.append(dict(mode='cipher',m=m,lengths=lengths,cap=cap,events=[list(e) for e in ev]))
    rng=random.Random(213900);booleans=[];cards=[]
    for i in range(64):
        n=3+i%5;booleans.append([[rng.choice([-1,1])*rng.randrange(1,n+1) for _ in range(1+rng.randrange(3))] for _ in range(4+i%9)])
    for i in range(128):
        n=1+i%7;cards.append(dict(bits=[rng.randrange(2) for _ in range(n)],lits=[rng.choice([-1,1])*(j+1) for j in range(n)],bound=rng.randrange(n+1)))
    save('zero',dict(mode='spin'));save('spin',dict(mode='spin'));save('php',dict(mode='php'));save('batch',dict(mode='batch',booleans=booleans,cards=cards,tiny=tiny))
    sources=[];views=[]
    for j in range(2):
        rng=random.Random(213001+j);C=list(range(83));rng.shuffle(C);R=list(range(82));rng.shuffle(R);S=sorted(rng.sample(range(82),30));rows=[];selected=[]
        for n in lens:
            h=rng.randrange(83);ss=[rng.choice(S) for _ in range(n-1)];rows.append(physical(C,R,h,ss));selected.append(ss)
        cs=cycles(R);lengths=[len(c) for c in cs];flat=list(itertools.chain.from_iterable(cs));u=C[0];labels=sorted(set(range(83))-{u})
        q=[flat.index(C.index(x)-1) for x in labels];mask=sorted(flat.index(s) for s in S)
        rawq=q[:];rawmask=mask[:];h,q,mask=canonicalize(lengths,q,mask)
        pi=list(range(83));random.Random(213101+j).shuffle(pi)
        src=dict(seed=213001+j,C=C,R=R,S=S,rows=rows,selected=selected,u=u,labels=labels,cycle_lengths=lengths,true_q=q,true_mask=mask,pi=pi,key_sha256=digest([C,R,S]),
                 raw_q=rawq,raw_mask=rawmask,slot_gauge=h,normalized_key_sha256=digest([u,lengths,q,mask]));sources.append(src)
        views.append(dict(name=f'source{j}',kind='source',pair=j,u=u,labels=labels,rows=rows,cycle_lengths=lengths))
        views.append(dict(name=f'global{j}',kind='global',pair=j,u=pi[u],labels=[pi[x] for x in labels],rows=[[pi[x] for x in r] for r in rows],cycle_lengths=lengths))
        rng=random.Random(213201+j);control=[]
        for r in rows:
            ss=tokens(r,u);cut=2*len(r)//3-1;p=ss[:cut];s=ss[cut:];rng.shuffle(p);rng.shuffle(s);control.append(inverse(p+s,u,r[0]))
        views.append(dict(name=f'control{j}',kind='control',pair=j,u=u,labels=labels,rows=control,cycle_lengths=lengths))
    for v in views:
        ev=sorted({(t,v['labels'].index(x)) for r in v['rows'] for t,x in enumerate(tokens(r[:2*len(r)//3],v['u']))})
        save(v['name'],dict(mode='cipher',m=82,lengths=v['cycle_lengths'],cap=30,events=[list(e) for e in ev]))
    bindings={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in [ROOT/'data/corpus.json',P/'PROTOCOL.md',P/'base.py',P/'model.py',P/'worker.py',P/'process.py',P/'run.py',Path(__file__)]}
    assert sha(P/'process.py')==sha(ROOT/'experiments/iv_native_cardinality/process.py')
    inp=dict(sources=sources,views=views,lengths=lens,jobs=jobs,tiny_oracles=[oracle(j) for j in tiny],bindings=bindings,
             runtime={str(Path(p)):sha(p) for p in [sys.executable,sys._base_executable,pysat.solvers.__file__,pysolvers.__file__]},
             process_copy_source_sha256=sha(ROOT/'experiments/iv_native_cardinality/process.py'),formula_metadata={v['name']:metadata(json.loads((P/jobs[v['name']]['path']).read_text())) for v in views},
             gauge_prior_bindings={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in [ROOT/'experiments/iv_cycle_gauge'/f for f in ['PROTOCOL.md','run.py','check.py','report.json','audit.json']]})
    (P/'inputs.json').write_text(json.dumps(inp,indent=2)+'\n');print('PREPARED',len(views),'tinySAT',sum(inp['tiny_oracles']),flush=True)
if __name__=='__main__':main()
