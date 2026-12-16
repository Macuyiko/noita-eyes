import copy,hashlib,itertools,json,random
from pathlib import Path
from search import search
from audit_core import validate
P=Path(__file__).resolve().parent;R=P.parents[1]
LIMITS=dict(tests=100000000,states=100000,seconds=30)
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()

def cycles(perm):
    todo=set(range(len(perm)));out=[]
    while todo:
        p=min(todo);cycle=[]
        while p in todo:todo.remove(p);cycle.append(p);p=perm[p]
        out.append(cycle)
    return sorted(out,key=lambda c:(len(c),c[0]))

def tokens(row,u):
    own={x:x for x in range(83) if x!=u};top=row[0]
    if top!=u:own[u]=own.pop(top)
    out=[]
    for c in row[1:]:x=own.pop(c);out.append(x);own[top]=x;top=c
    return out

def invert(ss,u,h):
    own={x:x for x in range(83) if x!=u};top=h
    if top!=u:own[u]=own.pop(top)
    row=[h]
    for x in ss:
        c=next(c for c,y in own.items() if y==x);own.pop(c);own[top]=x;row.append(c);top=c
    return row

def physical(C,perm,h,selectors):
    deck=C[:];p=deck.index(h);deck[0],deck[p]=deck[p],deck[0];row=[h]
    for s in selectors:
        row.append(deck[s+1]);deck[0],deck[s+1]=deck[s+1],deck[0];old=deck[1:]
        for p,new in enumerate(perm):deck[new+1]=old[p]
    return row

def payload(rows,u,lengths):
    labels=sorted(set(range(83))-{u});times={x:set() for x in labels}
    for row in rows:
        ss=tokens(row,u)
        for t,x in enumerate(ss[:2*len(row)//3-1]):times[x].add(t)
    return dict(lengths=lengths,cap=30,times=[sorted(times[x]) for x in labels],labels=labels,u=u,limits=LIMITS)

def plant(shapes,seed):
    rng=random.Random(seed);C=list(range(83));rng.shuffle(C);perm=list(range(82));rng.shuffle(perm);S=sorted(rng.sample(range(82),30));rows=[];selectors=[]
    for n in shapes:
        h=rng.randrange(83);ss=[rng.choice(S) for _ in range(n-1)];rows.append(physical(C,perm,h,ss));selectors.append(ss)
    cs=cycles(perm);flat=list(itertools.chain.from_iterable(cs));lengths=list(map(len,cs));u=C[0];labels=sorted(set(range(83))-{u})
    q=[flat.index(C.index(x)-1) for x in labels];mask=sorted(flat.index(s) for s in S)
    return dict(seed=seed,C=C,R=perm,S=S,rows=rows,selectors=selectors,u=u,cycle_lengths=lengths,true_q=q,true_mask=mask,key_sha256=sha(canonical([C,perm,S])))

def tiny_oracle(case):
    lengths=case['lengths'];m=sum(lengths);perm=[];at=0
    for size in lengths:perm+=list(range(at+1,at+size))+[at];at+=size
    count=0
    for q in itertools.permutations(range(m)):
        support=set()
        for x,ts in enumerate(case['times']):
            for t in ts:
                p=q[x]
                for _ in range(t):p=perm[p]
                support.add(p)
        count+=len(support)<=case['cap']
    return count

def main():
    assert not (P/'inputs.json').exists()
    corpuspath=R/'data/corpus.json';corpus=json.loads(corpuspath.read_bytes());shapes=[len(corpus['full'][n]) for n in corpus['names']];assert sum(shapes)==1036
    rng=random.Random(354800);tiny=[]
    for i in range(48):
        m=2+i%5;perm=list(range(m));rng.shuffle(perm);lengths=list(map(len,cycles(perm)));cap=1+i%(m-1)
        if i%2:
            q=list(range(m));rng.shuffle(q);S=set(rng.sample(range(m),cap));times=[[] for _ in range(m)]
            for x in range(m):
                for t in range(7):
                    p=q[x]
                    for _ in range(t):p=perm[p]
                    if p in S and rng.randrange(2):times[x].append(t)
        else:times=[[t for t in range(7) if rng.randrange(3)==0] for _ in range(m)]
        # Positive construction above used the random physical permutation;
        # transport q to its canonical cycles before determining events is not
        # needed: q ranges over every slot in the exhaustive oracle.
        case=dict(lengths=lengths,cap=cap,times=times);answer=tiny_oracle(case);result=search(times,lengths,cap,LIMITS)
        assert result['status']!='UNKNOWN' and (result['status']=='SAT')==bool(answer);validate(result,times,lengths,cap,LIMITS)
        tiny.append(dict(case=case,oracle_count=answer,result=result))
    budget=[]
    for field in ('tests','states'):
        limits=dict(LIMITS);limits[field]=0;result=search([[0],[0]],[2],1,limits)
        assert result['status']=='UNKNOWN';validate(result,[[0],[0]],[2],1,limits);budget.append(dict(limits=limits,result=result))
    damaged=0
    for kind in ('SAT','UNSAT'):
        item=next(v for v in tiny if v['result']['status']==kind);bad=copy.deepcopy(item['result'])
        if kind=='SAT':bad['q']=[0]*sum(item['case']['lengths'])
        else:bad['nodes'][bad['root']]['support']='0xffff'
        try:validate(bad,item['case']['times'],item['case']['lengths'],item['case']['cap'],LIMITS)
        except AssertionError:damaged+=1
        else:raise AssertionError('damaged certificate accepted')
    assert damaged==2
    (P/'preflight.json').write_bytes(canonical(dict(tiny=tiny,budget=budget,damaged_rejections=damaged))+b'\n')
    sources=[plant(shapes,354001+i) for i in range(2)];jobs=[]
    for i,source in enumerate(sources):
        jobs.append(dict(name=f'source{i}',kind='source',pair=i,payload=payload(source['rows'],source['u'],source['cycle_lengths'])))
        rng=random.Random(354201+i);control=[]
        for row in source['rows']:
            ss=tokens(row,source['u']);at=2*len(row)//3-1;a,b=ss[:at],ss[at:];rng.shuffle(a);rng.shuffle(b);control.append(invert(a+b,source['u'],row[0]))
        jobs.append(dict(name=f'control{i}',kind='control',pair=i,rows=control,payload=payload(control,source['u'],source['cycle_lengths'])))
    inputs=dict(corpus_sha256=sha(corpuspath.read_bytes()),shapes=shapes,limits=LIMITS,sources=sources,jobs=jobs,preflight_sha256=sha((P/'preflight.json').read_bytes()),code_hashes={p:sha((P/p).read_bytes()) for p in ('PLAN.md','search.py','audit_core.py','prepare.py')})
    (P/'inputs.json').write_bytes(canonical(inputs)+b'\n')
    for job in jobs:(P/(job['name']+'.job.json')).write_bytes(canonical(job['payload'])+b'\n')
    print(json.dumps(dict(preflight='PASS',tiny_cases=48,positives=sum(v['oracle_count']>0 for v in tiny),negative=sum(v['oracle_count']==0 for v in tiny),cycle_lengths=[s['cycle_lengths'] for s in sources],jobs=[j['name'] for j in jobs])))

if __name__=='__main__':main()
