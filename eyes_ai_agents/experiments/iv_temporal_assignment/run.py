import hashlib,itertools,json,math,random,time
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()

def assignment(cost):
    n=len(cost);u=[0]*(n+1);v=[0]*(n+1);p=[0]*(n+1);way=[0]*(n+1)
    for i in range(1,n+1):
        p[0]=i;j0=0;mn=[10**30]*(n+1);used=[False]*(n+1)
        while True:
            used[j0]=True;i0=p[j0];delta=10**30;j1=0
            for j in range(1,n+1):
                if not used[j]:
                    cur=cost[i0-1][j-1]-u[i0]-v[j]
                    if cur<mn[j]:mn[j]=cur;way[j]=j0
                    if mn[j]<delta:delta=mn[j];j1=j
            for j in range(n+1):
                if used[j]:u[p[j]]+=delta;v[j]-=delta
                else:mn[j]-=delta
            j0=j1
            if p[j0]==0:break
        while j0:
            j1=way[j0];p[j0]=p[j1];j0=j1
    match=[0]*n
    for j in range(1,n+1):match[p[j]-1]=j-1
    return match,u[1:],v[1:]

def tokens(raw,head,n):
    own={x:x for x in range(n) if x!=head};top=head;out=[]
    for t,c in enumerate(raw):
        if t==0:
            if c!=head:own[head]=own.pop(c)
        else:
            x=own.pop(c);out.append(x);own[top]=x
        top=c
    return out

def invert(h,stream,u,n):
    own={x:x for x in range(n) if x!=u};top=u;raw=[h]
    if h!=u:own[u]=own.pop(h)
    top=h
    for token in stream:
        c=next(c for c,x in own.items() if x==token);del own[c];own[top]=token;raw.append(c);top=c
    return raw

def physical(C,R,h,ss):
    deck=C[:];j=deck.index(h);deck[0],deck[j]=deck[j],deck[0];out=[h]
    for s in ss:
        out.append(deck[s+1]);deck[0],deck[s+1]=deck[s+1],deck[0];old=deck[1:]
        for a,b in enumerate(R):deck[b+1]=old[a]
    return out

def matrix(streams,labels):
    T=max(map(len,streams));counts=[];sizes=[];index={x:i for i,x in enumerate(labels)}
    for t in range(T):
        row=[0]*len(labels)
        for ss in streams:
            if t<len(ss):row[index[ss[t]]]+=1
        counts.append(row);sizes.append(sum(row))
    scale=math.lcm(*(sizes[t]*sizes[t+1] for t in range(T-1)))
    C=[[0]*len(labels) for _ in labels]
    for t in range(T-1):
        w=scale//(sizes[t]*sizes[t+1]);before=[(j,a) for j,a in enumerate(counts[t]) if a];after=[(i,a) for i,a in enumerate(counts[t+1]) if a]
        for i,a in after:
            for j,b in before:C[i][j]+=w*a*b
    return C,scale

def required(streams,G,n):
    state=list(range(n));A=set()
    for t in range(max(map(len,streams))):
        for ss in streams:
            if t<len(ss):A.add(state[ss[t]])
        state=[None if x is None else G[x] for x in state]
    return sorted(A)

def fit(prefix,n):
    start=time.monotonic();records=[]
    for u in range(n):
        if time.monotonic()-start>60:return dict(status='UNKNOWN_SAFETY',heads=records)
        labels=[x for x in range(n) if x!=u];ss=[tokens(r,u,n) for r in prefix];C,scale=matrix(ss,labels);q,du,dv=assignment([[-a for a in row] for row in C]);G=[None]*n
        for i,j in enumerate(q):G[labels[i]]=labels[j]
        A=required(ss,G,n);records.append(dict(head=u,G=G,A=A,score=sum(C[i][q[i]] for i in range(n-1)),scale=scale,dual_u=du,dual_v=dv,matrix_sha256=digest(C),key_sha256=digest([u,G,A])))
    best=min(range(n),key=lambda i:(len(records[i]['A']),-records[i]['score'],i))
    return dict(status='FINISHED',heads=records,selected=best,seconds=time.monotonic()-start)

def main():
    assert not (P/'report.json').exists();corpus=json.loads((ROOT/'data/corpus.json').read_text());lengths=[len(corpus['full'][n]) for n in corpus['names']];assert sum(lengths)==1036
    tiny=0;rng=random.Random(198800)
    for n in range(1,7):
        for _ in range(12):
            C=[[rng.randrange(-20,21) for j in range(n)] for i in range(n)];q,u,v=assignment(C);assert sum(C[i][q[i]] for i in range(n))==min(sum(C[i][p[i]] for i in range(n)) for p in itertools.permutations(range(n)));tiny+=1
    ideal=[]
    for m in range(1,5):
        for G in itertools.permutations(range(m)):
            for bits in range(1<<m):
                A={x for x in range(m) if bits>>x&1};state=list(range(m));B=[]
                for t in range(m+2):B.append([int(state[x] in A) for x in range(m)]);state=[G[x] for x in state]
                C=[[sum(B[t+1][x]*B[t][y] for t in range(len(B)-1)) for y in range(m)] for x in range(m)];q,u,v=assignment([[-a for a in row] for row in C]);assert sum(C[x][q[x]] for x in range(m))==sum(C[x][G[x]] for x in range(m));assert all(B[t+1][x]==B[t][q[x]] for t in range(len(B)-1) for x in range(m));ideal.append([list(G),sorted(A),q])
    datasets=[];sources=[]
    for seed,pi_seed,ctl_seed in [(198001,198101,198201),(198002,198102,198202)]:
        rng=random.Random(seed);C=list(range(83));rng.shuffle(C);R=list(range(82));rng.shuffle(R);S=sorted(rng.sample(range(82),30));G=[None]*83
        for i,x in enumerate(C[1:]):G[x]=C[1+R[i]]
        A=sorted(C[1+s] for s in S);rows=[];selections=[]
        for N in lengths:
            h=rng.randrange(83);ss=[rng.choice(S) for _ in range(N-1)];rows.append(physical(C,R,h,ss));selections.append(ss)
        pi=list(range(83));random.Random(pi_seed).shuffle(pi);control=[];rngc=random.Random(ctl_seed)
        for row in rows:
            ss=tokens(row,C[0],83);cut=2*len(row)//3-1;pre=ss[:cut];suf=ss[cut:];rngc.shuffle(pre);rngc.shuffle(suf);control.append(invert(row[0],pre+suf,C[0],83))
        source=dict(seed=seed,C=C,R=R,S=S,G=G,A=A,rows=rows,selected=selections,pi_seed=pi_seed,pi=pi,control_seed=ctl_seed,control=control,key_sha256=digest([C,R,S]))
        sources.append(source)
        datasets.extend([dict(name=f'source{seed}',rows=rows),dict(name=f'global{pi_seed}',rows=[[pi[x] for x in r] for r in rows]),dict(name=f'control{ctl_seed}',rows=control)])
    (P/'inputs.json').write_text(json.dumps(dict(sources=sources,datasets=datasets),indent=2)+'\n')
    fits=[]
    for d in datasets:
        prefix=[r[:2*len(r)//3] for r in d['rows']];result=fit(prefix,83)
        if result['status']=='FINISHED':
            best=result['heads'][result['selected']];allss=[tokens(r,best['head'],83) for r in d['rows']];state=list(range(83));ok=total=0
            for t in range(max(map(len,allss))):
                for r,ss in zip(d['rows'],allss):
                    if t<len(ss) and t>=2*len(r)//3-1:total+=1;ok+=state[ss[t]] in best['A']
                state=[None if x is None else best['G'][x] for x in state]
            result['suffix']=[ok,total]
        fits.append(dict(name=d['name'],result=result));print(d['name'],result['status'],len(result['heads'][result['selected']]['A']) if result['status']=='FINISHED' else None,flush=True)
    gate=all(f['result']['status']=='FINISHED' and len(f['result']['heads'][f['result']['selected']]['A'])<=30 for f in fits if not f['name'].startswith('control'))
    out=dict(status='SOURCE_GATE_PASS' if gate else 'SOURCE_GATE_FAILED',assignment_tiny_cases=tiny,ideal_cases=len(ideal),ideal_digest=digest(ideal),fits=fits,actual_jobs='UNRUN_PENDING_SEPARATE_PROTOCOL' if gate else 'UNRUN_FAILED_SOURCE_GATE',bindings={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in (ROOT/'data/corpus.json',P/'PROTOCOL.md',P/'run.py',P/'inputs.json')})
    (P/'report.json').write_text(json.dumps(out,indent=2)+'\n');print(out['status'],flush=True)
if __name__=='__main__':main()
