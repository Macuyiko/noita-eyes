import hashlib,itertools,json,random,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
FULL=dict(tests=100000000,states=1000000,seconds=100)
TINY=dict(tests=1000000,states=100000,seconds=5)

def cycles(R):
    todo=set(range(len(R)));cs=[]
    while todo:
        c=[];p=min(todo)
        while p in todo:todo.remove(p);c.append(p);p=R[p]
        cs.append(c)
    return sorted(cs,key=lambda c:(len(c),c[0]))

def image(lengths,t,p):
    b=0
    for n in lengths:
        if p<b+n:return b+(p-b+t)%n
        b+=n

def tokens(row,u):
    own={x:x for x in range(83) if x!=u};top=u;out=[]
    for j,c in enumerate(row):
        if j==0:
            if c!=u:own[u]=own.pop(c)
        else:x=own.pop(c);out.append(x);own[top]=x
        top=c
    return out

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

def priority(rows,u):
    base=sorted(set(range(83))-{u});T={x:set() for x in base};freq={x:0 for x in base}
    for raw in rows:
        for t,x in enumerate(tokens(raw[:2*len(raw)//3],u)):T[x].add(t);freq[x]+=1
    labels=sorted(base,key=lambda x:(-len(T[x]),-freq[x],x))
    return labels,[sorted(T[x]) for x in labels]

def canonical(lengths,q,S):
    inverse=[q.index(p) for p in range(len(q))];words=[];b=0
    for n in lengths:
        word=inverse[b:b+n];j=word.index(min(word));words.append((n,word[j:]+word[:j]));b+=n
    words.sort(key=lambda v:(v[0],v[1][0]));flat=[x for n,w in words for x in w];qq=[flat.index(x) for x in range(len(q))]
    h=[qq[inverse[p]] for p in range(len(q))];return qq,sorted(h[p] for p in S)

def oracle(j):
    return any(len({image(j['lengths'],t,q[x]) for x,T in enumerate(j['times']) for t in T})<=j['cap'] for q in itertools.permutations(range(j['m'])))

def main():
    assert not (P/'inputs.json').exists();(P/'jobs').mkdir(exist_ok=True);jobs={}
    def save(name,j):
        p=P/'jobs'/(name+'.json');p.write_text(json.dumps(j,indent=2)+'\n');jobs[name]=dict(path='jobs/'+p.name,sha256=sha(p))
    corpus=json.loads((ROOT/'data/corpus.json').read_text());lens=[len(corpus['full'][n]) for n in corpus['names']];assert sum(lens)==1036
    rng=random.Random(214800);tiny=[]
    for i in range(32):
        m=2+i%4;R=list(range(m));rng.shuffle(R);lengths=sorted(len(c) for c in cycles(R));cap=1+(i//4)%(m-1)
        if i%2==0:
            q=list(range(m));rng.shuffle(q);S=set(rng.sample(range(m),cap));times=[[t for t in range(7) if image(lengths,t,q[x]) in S and rng.randrange(2)] for x in range(m)]
        else:times=[[t for t in range(7) if rng.randrange(3)==0] for x in range(m)]
        tiny.append(dict(mode='cipher',m=m,lengths=lengths,cap=cap,times=times,budget=TINY.copy()))
    positives=[j for j in tiny if oracle(j)];assert positives
    zeros=[]
    for k in ['tests','states','seconds']:
        j=json.loads(json.dumps(positives[0]));j['budget'][k]=0;zeros.append(j)
    save('zero',dict(mode='spin'));save('spin',dict(mode='spin'));save('batch',dict(mode='batch',tiny=tiny,zero_limits=zeros))
    sources=[];views=[]
    for j in range(2):
        rng=random.Random(214001+j);C=list(range(83));rng.shuffle(C);R=list(range(82));rng.shuffle(R);S=sorted(rng.sample(range(82),30));rows=[];selected=[]
        for n in lens:
            h=rng.randrange(83);ss=[rng.choice(S) for _ in range(n-1)];rows.append(physical(C,R,h,ss));selected.append(ss)
        lengths=[len(c) for c in cycles(R)];flat=list(itertools.chain.from_iterable(cycles(R)));u=C[0];labels,times=priority(rows,u)
        q=[flat.index(C.index(x)-1) for x in labels];mask=sorted(flat.index(p) for p in S);q,mask=canonical(lengths,q,mask)
        pi=list(range(83));random.Random(214101+j).shuffle(pi)
        sources.append(dict(seed=214001+j,C=C,R=R,S=S,rows=rows,selected=selected,u=u,labels=labels,cycle_lengths=lengths,true_q=q,true_mask=mask,pi=pi,key_sha256=digest([C,R,S]),normalized_key_sha256=digest([u,lengths,labels,q,mask])))
        views.append(dict(name=f'source{j}',kind='source',pair=j,u=u,labels=labels,rows=rows,cycle_lengths=lengths))
        views.append(dict(name=f'global{j}',kind='global',pair=j,u=pi[u],labels=[pi[x] for x in labels],rows=[[pi[x] for x in r] for r in rows],cycle_lengths=lengths))
        rng=random.Random(214201+j);cr=[]
        for raw in rows:
            ss=tokens(raw,u);cut=2*len(raw)//3-1;p=ss[:cut];s=ss[cut:];rng.shuffle(p);rng.shuffle(s);cr.append(inverse(p+s,u,raw[0]))
        clabels,_=priority(cr,u);views.append(dict(name=f'control{j}',kind='control',pair=j,u=u,labels=clabels,rows=cr,cycle_lengths=lengths))
    for v in views:
        ts={x:set() for x in v['labels']}
        for raw in v['rows']:
            for t,x in enumerate(tokens(raw[:2*len(raw)//3],v['u'])):ts[x].add(t)
        save(v['name'],dict(mode='cipher',m=82,lengths=v['cycle_lengths'],cap=30,times=[sorted(ts[x]) for x in v['labels']],budget=FULL.copy()))
    source_files=['PROTOCOL.md','prepare.py','search.py','proof.py','worker.py','run.py','process.py']
    bindings={str((P/f).relative_to(ROOT)).replace('\\','/'):sha(P/f) for f in source_files};bindings['data/corpus.json']=sha(ROOT/'data/corpus.json')
    prior=[ROOT/'experiments/iv_cycle_gauge'/f for f in ['audit.json','report.json','check.py']]+[ROOT/'experiments/iv_reserve_budget'/f for f in ['audit.json','report.json','search.py']]
    inp=dict(sources=sources,views=views,lengths=lens,jobs=jobs,tiny_oracles=[oracle(j) for j in tiny],bindings=bindings,
             runtime={str(Path(sys.executable)):sha(sys.executable)},prior_bindings={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in prior})
    (P/'inputs.json').write_text(json.dumps(inp,indent=2)+'\n');print('Prepared32tiny',sum(inp['tiny_oracles']),'SAT/fourfullfits',flush=True)
if __name__=='__main__':main()
