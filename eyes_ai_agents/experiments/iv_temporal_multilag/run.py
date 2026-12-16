import hashlib,importlib.util,itertools,json,math,random,time
from pathlib import Path
import numpy as np
assert np.__version__=='2.5.4'
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OLD=P.parent/'iv_temporal_assignment'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
spec=importlib.util.spec_from_file_location('n198_helpers',OLD/'run.py');helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
assert sha(OLD/'run.py')==json.loads((OLD/'report.json').read_text())['bindings']['experiments/iv_temporal_assignment/run.py']

def matrices(streams,labels,L=8):
    index={x:i for i,x in enumerate(labels)};T=max(map(len,streams));F=np.zeros((T,len(labels)),dtype=np.int64)
    for ss in streams:
        for t,x in enumerate(ss):F[t,index[x]]+=1
    sizes=F.sum(axis=1).tolist();scale=math.lcm(*(sizes[t]*sizes[t+l] for l in range(1,L+1) for t in range(T-l)));C=np.zeros((L,len(labels),len(labels)),dtype=np.int64)
    for l in range(1,L+1):
        for t in range(T-l):C[l-1]+=np.outer(F[t+l],F[t])*(scale//(sizes[t]*sizes[t+l]))
    assert 2*int(C.sum())<2**63
    return C,scale

def scores(C,gs):
    b,m=gs.shape;power=np.tile(np.arange(m),(b,1));out=np.zeros(b,dtype=np.int64);row=np.arange(b)[:,None];x=np.arange(m)[None,:]
    for lag in range(len(C)):
        power=gs[row,power];out+=C[lag,x,power].sum(axis=1)
    return out

def neighbors(g):
    pairs=list(itertools.combinations(range(len(g)),2));a=np.array([p[0] for p in pairs]);b=np.array([p[1] for p in pairs]);gs=np.tile(g,(len(pairs),1));gs[np.arange(len(pairs)),a],gs[np.arange(len(pairs)),b]=gs[np.arange(len(pairs)),b],gs[np.arange(len(pairs)),a]
    return pairs,gs

def fit(prefix,u):
    begun=time.monotonic();labels=[x for x in range(83) if x!=u];ss=[helper.tokens(r,u,83) for r in prefix];C,scale=matrices(ss,labels);q,du,dv=helper.assignment((-C[0]).tolist());g=np.array(q,dtype=np.int64);states=[];batches=[];status='PASS_LIMIT'
    def save():
        G=[None]*83
        for i,j in enumerate(g):G[labels[i]]=labels[int(j)]
        A=helper.required(ss,G,83);states.append(dict(G=G,A=A,score=int(scores(C,g[None,:])[0]),key_sha256=digest([u,G,A])))
    save()
    for step in range(64):
        if time.monotonic()-begun>120:status='UNKNOWN_SAFETY';break
        pairs,gs=neighbors(g);values=scores(C,gs);j=int(np.argmax(values));best=int(values[j]);accept=best>states[-1]['score'];batches.append(dict(step=step,candidate_count=len(pairs),scores_sha256=digest(values.tolist()),best_pair=list(pairs[j]),best_score=best,accepted=accept))
        if not accept:status='LOCAL_MAXIMUM';break
        g=gs[j].copy();save()
    selected=min(range(len(states)),key=lambda j:(len(states[j]['A']),-states[j]['score'],j))
    return dict(status=status,head=u,scale=scale,matrix_sha256=digest(C.tolist()),initial_dual_u=du,initial_dual_v=dv,states=states,batches=batches,selected=selected,seconds=time.monotonic()-begun)

def preflight():
    rng=random.Random(199800)
    for n in range(1,7):
        for _ in range(12):
            C=[[rng.randrange(-20,21) for j in range(n)] for i in range(n)];q,u,v=helper.assignment(C);assert sum(C[i][q[i]] for i in range(n))==min(sum(C[i][p[i]] for i in range(n)) for p in itertools.permutations(range(n)))
    rng=random.Random(199900);rolling=[]
    for i in range(64):
        m=2+i%5;L=1+i%8;C=np.array([[[rng.randrange(10) for y in range(m)] for x in range(m)] for l in range(L)],dtype=np.int64);g=list(range(m));rng.shuffle(g);pairs,gs=neighbors(np.array(g));value=scores(C,gs).tolist();literal=[]
        for gg in gs.tolist():
            total=0
            for l in range(1,L+1):
                for x in range(m):
                    y=x
                    for _ in range(l):y=gg[y]
                    total+=int(C[l-1,x,y])
            literal.append(total)
        assert value==literal;rolling.append([C.tolist(),g,pairs,value])
    ideal=0
    for m in range(1,5):
        perms=list(itertools.permutations(range(m)))
        for G in perms:
            for bits in range(1<<m):
                B=[];state=list(range(m))
                for t in range(m+10):B.append([(bits>>state[x])&1 for x in range(m)]);state=[G[x] for x in state]
                C=np.array([[[sum(B[t+l][x]*B[t][y] for t in range(len(B)-l)) for y in range(m)] for x in range(m)] for l in range(1,9)],dtype=np.int64);vals=scores(C,np.array(perms));truth=int(scores(C,np.array([G]))[0]);assert int(vals.max())==truth
                # Each individual lag is checked directly, avoiding power-of-power confusion.
                for l in range(1,9):
                    power=[]
                    for x in range(m):
                        y=x
                        for _ in range(l):y=G[y]
                        power.append(y)
                    assert sum(int(C[l-1,x,power[x]]) for x in range(m))==max(sum(int(C[l-1,x,q[x]]) for x in range(m)) for q in perms)
                ideal+=1
    return dict(assignment_cases=72,batch_cases=64,batch_digest=digest(rolling),ideal_cases=ideal)

def main():
    assert not (P/'report.json').exists();calibration=preflight();corpus=json.loads((ROOT/'data/corpus.json').read_text());lengths=[len(corpus['full'][n]) for n in corpus['names']];assert sum(lengths)==1036;sources=[];datasets=[]
    for seed,pi_seed,ctl_seed in [(199001,199101,199201),(199002,199102,199202)]:
        rng=random.Random(seed);C=list(range(83));rng.shuffle(C);R=list(range(82));rng.shuffle(R);S=sorted(rng.sample(range(82),30));rows=[];sels=[];G=[None]*83
        for i,x in enumerate(C[1:]):G[x]=C[R[i]+1]
        for N in lengths:
            h=rng.randrange(83);ss=[rng.choice(S) for _ in range(N-1)];rows.append(helper.physical(C,R,h,ss));sels.append(ss)
        pi=list(range(83));random.Random(pi_seed).shuffle(pi);rngc=random.Random(ctl_seed);controls=[]
        for row in rows:
            ss=helper.tokens(row,C[0],83);cut=2*len(row)//3-1;pre=ss[:cut];suf=ss[cut:];rngc.shuffle(pre);rngc.shuffle(suf);controls.append(helper.invert(row[0],pre+suf,C[0],83))
        src=dict(seed=seed,C=C,R=R,S=S,G=G,A=sorted(C[s+1] for s in S),rows=rows,selected=sels,pi_seed=pi_seed,pi=pi,control_seed=ctl_seed,control=controls,key_sha256=digest([C,R,S]));sources.append(src)
        datasets.extend([dict(name=f'source{seed}',head=C[0],rows=rows),dict(name=f'global{pi_seed}',head=pi[C[0]],rows=[[pi[x] for x in r] for r in rows]),dict(name=f'control{ctl_seed}',head=C[0],rows=controls)])
    (P/'inputs.json').write_text(json.dumps(dict(sources=sources,datasets=datasets),indent=2)+'\n');fits=[]
    for d in datasets:
        result=fit([r[:2*len(r)//3] for r in d['rows']],d['head']);key=result['states'][result['selected']];ok=total=0
        for row in d['rows']:
            for t,x in enumerate(helper.tokens(row,d['head'],83)):
                if t<2*len(row)//3-1:continue
                for _ in range(t):x=key['G'][x]
                total+=1;ok+=x in key['A']
        result['suffix']=[ok,total];fits.append(dict(name=d['name'],result=result));print(d['name'],result['status'],'support',len(key['A']),'moves',len(result['states'])-1,'seconds',round(result['seconds'],3),flush=True)
    gate=all(f['result']['status']!='UNKNOWN_SAFETY' and len(f['result']['states'][f['result']['selected']]['A'])<=30 for f in fits if not f['name'].startswith('control'))
    binary=Path(np._core._multiarray_umath.__file__)
    out=dict(status='CONDITIONAL_GATE_PASS' if gate else 'CONDITIONAL_GATE_FAILED',calibration=calibration,fits=fits,unknown_head_jobs='UNRUN_REQUIRES_NEW_PROTOCOL' if gate else 'UNRUN_FAILED_CONDITIONAL_GATE',actual_jobs='UNRUN',numpy_version=np.__version__,numpy_binary_sha256=sha(binary),bindings={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in (ROOT/'data/corpus.json',P/'PROTOCOL.md',P/'run.py',P/'inputs.json',OLD/'run.py',OLD/'report.json')});(P/'report.json').write_text(json.dumps(out,indent=2)+'\n');print(out['status'],flush=True)
if __name__=='__main__':main()
