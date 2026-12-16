import collections,importlib.util,itertools,json,random,time
from pathlib import Path
import prototype as P
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
dep=ROOT/'experiments/moving_local_faces/run.py';spec=importlib.util.spec_from_file_location('faces',dep);faces=importlib.util.module_from_spec(spec);spec.loader.exec_module(faces)
sha,digest=faces.sha,faces.digest
WINDOWS=[('E2',40,71,'E2',75),('E4',69,102,'W4',72),('W1',29,57,'E2',34),('E1',34,50,'W1',34)]
def traces(rows,external):
    paths={};pairs={}
    for n,row in rows.items():
        loc=list(range(1,84));blank=0;seq=[0];record={}
        for t,c in enumerate(row):
            if external and t==0:continue
            target=loc[c];record[t]=(blank,target);loc[c],blank=blank,target;seq.append(blank)
        paths[n]=seq;pairs[n]=record
    return paths,pairs
def transported(pairs,trim):
    windows=WINDOWS.copy();windows[2]=('W1',29+trim,57,'E2',34+trim);out=[]
    for a,s,e,b,t in windows:
        m={}
        for k in range(e-s):
            for x,y in zip(pairs[a][s+k],pairs[b][t+k]):assert m.get(x,y)==y;m[x]=y
        assert len(set(m.values()))==len(m);out.append(m)
    return out
def history_ok(R,paths):
    for seq in paths.values():
        previous=None;last={}
        for x in seq:
            block=min(x,R[x],R[R[x]])
            if block==previous or last.get(block)==x:return False
            last[block]=x;previous=block
    return True
def allowed(n,paths):
    forbidden=set();intervals=[[]for _ in range(n)]
    for seq in paths.values():
        last={}
        for i,x in enumerate(seq):
            if i:forbidden.add(tuple(sorted((seq[i-1],x))))
            if x in last:intervals[x].append(set(seq[last[x]+1:i]))
            last[x]=i
    out=[]
    for t in itertools.combinations(range(n),3):
        if any(pair in forbidden for pair in itertools.combinations(t,2)):continue
        if all(all((set(t)-{x})&interval for interval in intervals[x])for x in t):out.append(t)
    return out
def solve(n,maps,paths,seconds=60,nodecap=200000):
    begin=time.monotonic();triples=allowed(n,paths);white=set(triples);byrow=[[]for _ in range(n)];edge_support=set()
    for t in triples:
        edge_support.update(itertools.permutations(t,2))
        for x in t:byrow[x].append(tuple(y for y in t if y!=x))
    model=faces.build(n,maps)
    for c,edges in enumerate(model['classes']):model['valid'][c]&=all(edge in edge_support for edge in edges)
    def choices(R,I,x):
        out=[]
        for a,b in byrow[x]:
            for y,z in [(a,b),(b,a)]:
                ids=[model['index'][x,y],model['index'][y,z],model['index'][z,x]]
                if all(faces.fits(model,R,I,c)for c in ids):out.append((y,z))
        return out
    def apply(R,I,x,y,z):
        for a,b in [(x,y),(y,z),(z,x)]:
            state=faces.assign(model,R,I,model['index'][a,b])
            if state is None:return None
            R,I=state
            for v in range(n):
                if R[v]!=-1 and R[R[v]]!=-1:
                    if tuple(sorted((v,R[v],R[R[v]])))not in white:return None
        return R,I
    nodes=0
    def visit(R,I):
        nonlocal nodes
        nodes+=1
        if nodes>nodecap or time.monotonic()-begin>=seconds:return None,'UNKNOWN',None
        row=None;opts=None
        for x in range(n):
            if R[x]!=-1:continue
            possible=choices(R,I,x)
            if opts is None or len(possible)<len(opts):row=x;opts=possible
            if not possible:break
        if row is None:return R,'SAT',None
        children=[]
        for y,z in opts:
            state=apply(R,I,row,y,z)
            if state is None:children.append([[y,z],None]);continue
            witness,status,proof=visit(*state)
            if status!='EXHAUSTED':return witness,status,None
            children.append([[y,z],proof])
        return None,'EXHAUSTED',dict(row=row,children=children)
    R,status,proof=visit([-1]*n,[-1]*n);rec=dict(status=status,nodes=nodes,seconds=time.monotonic()-begin,allowed_triples=len(triples),proof=proof)
    if R is not None:assert faces.valid(R,maps)and history_ok(R,paths);rec.update(R=R,key_sha256=digest(R))
    return rec
def preflight():
    count=0;rng=random.Random(816999)
    for packets,length in [(3,5),(4,4)]:
        key=list(range(3*packets-1));heads=[];inverse=[]
        for command in range(2*(packets-1)):
            p=P.operation(command,packets);assert sorted(p)==list(range(3*packets));heads.append(p[0]);inverse.append(p.index(0))
        assert not set(heads)&set(inverse)
        for size in range(length+1):
            for word in itertools.product(range(2*(packets-1)),repeat=size):
                out=P.encrypt(word,key,packets);assert P.decrypt(out,key,packets)==list(word)and all(a!=b for a,b in zip(out,out[1:]))
                board,frame=P.initial(key,packets)
                for command in word:frame,_=P.step(board,frame,command,packets)
                for command in reversed(word):frame=P.undo(board,frame,command,packets)
                assert board==[None]+key and frame==list(range(3*packets));count+=1
    for _ in range(32):
        key=rng.sample(range(83),83);rel=rng.sample(range(83),83);word=[rng.randrange(54)for _ in range(64)]
        a=P.encrypt(word,key);b=P.encrypt(word,[rel[x]for x in key]);assert b==[rel[x]for x in a]
    return dict(exhaustive_words=count,covariance_cases=32)
def source(rows,seed,external):
    rng=random.Random(seed);key=rng.sample(range(83),83);alphabet=list(range(0,54,2))+[2*b+1 for b in rng.sample(range(27),10)]
    cells=[(n,t)for n,r in rows.items()for t in range(int(external),len(r))];parent={c:c for c in cells}
    def find(c):
        while parent[c]!=c:parent[c]=parent[parent[c]];c=parent[c]
        return c
    for a,s,e,b,t in WINDOWS:
        for k in range(e-s):parent[find((b,t+k))]=find((a,s+k))
    draws={c:rng.choice(alphabet)for c in sorted({find(c)for c in cells})};inputs={};data={}
    for n,row in rows.items():
        word=[draws[find((n,t))]for t in range(int(external),len(row))];ct=P.encrypt(word,key)
        assert P.decrypt(ct,key)==word;inputs[n]=word;data[n]=([rng.randrange(83)]if external else[])+ct
    assert len({c for n,r in data.items()for c in r[int(external):]})==83 and len(set(c for w in inputs.values()for c in w))==37
    chart=[0]+[key.index(c)+1 for c in range(83)];inv={s:i for i,s in enumerate(chart)};R=[inv[3*(s//3)+(s%3+1)%3]for s in chart]
    paths,pairs=traces(data,external);maps=transported(pairs,0);assert faces.valid(R,maps)and history_ok(R,paths)
    return dict(seed=seed,external=external,key=key,key_sha256=digest(key),alphabet=alphabet,inputs=inputs,rows=data,R=R,maps=maps,paths=paths)
def main():
    begin=time.monotonic();checks=preflight();print('CODEC',checks,flush=True);rng=random.Random(816998);tiny=[]
    for n in [6,9]:
        covers=[list(p)for p in itertools.permutations(range(n))if all(p[x]!=x and p[p[p[x]]]==x for x in range(n))];assert len(covers)=={6:40,9:2240}[n]
        for case in range(20):
            if case<10:
                R=covers[rng.randrange(len(covers))];blocks=[];unused=set(range(n))
                while unused:
                    x=min(unused);b=[x,R[x],R[R[x]]];blocks.append(b);unused-=set(b)
                perm=rng.sample(range(len(blocks)),len(blocks));shifts=[rng.randrange(3)for _ in blocks];p={x:blocks[perm[b]][(i+shifts[b])%3]for b,block in enumerate(blocks)for i,x in enumerate(block)}
                domain=rng.sample(range(n),n//2);maps=[{x:p[x]for x in domain}];seq=[0];last={next(b for b,block in enumerate(blocks)if 0 in block):0}
                for _ in range(8):
                    prev=next(b for b,block in enumerate(blocks)if seq[-1]in block);b=rng.choice([b for b in range(len(blocks))if b!=prev]);x=rng.choice([x for x in blocks[b]if x!=last.get(b)]);last[b]=x;seq.append(x)
                paths={'p':seq}
            else:
                domain=rng.sample(range(n),n//2);maps=[dict(zip(domain,rng.sample(range(n),len(domain))))];paths={'p':[0]+[rng.randrange(n)for _ in range(8)]}
            truth=[R for R in covers if faces.valid(R,maps)and history_ok(R,paths)];fit=solve(n,maps,paths,5)
            assert fit['status']==('SAT'if truth else'EXHAUSTED');tiny.append(dict(n=n,maps=maps,paths=paths,truth=len(truth),fit=fit))
    (HERE/'tiny.json').write_text(json.dumps(tiny,indent=2)+'\n');corpus=ROOT/'data/corpus.json';rows=json.loads(corpus.read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    sources=[source(rows,816000+i,bool(i))for i in range(2)];sourcefits=[];gate=True
    for src in sources:
        fit=solve(84,src['maps'],src['paths']);sourcefits.append(fit);print('SOURCE',src['seed'],fit['status'],fit['allowed_triples'],fit['nodes'],round(fit['seconds'],3),flush=True)
        if fit['status']!='SAT':gate=False;break
        packet=lambda R:{frozenset((x,R[x],R[R[x]]))for x in range(84)}
        fit['true_packet_partition']=packet(fit['R'])==packet(src['R'])
    inputs=dict(sources=sources);(HERE/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n');actual={}
    if gate:
        for external in [False,True]:
            paths,pairs=traces(rows,external)
            for trim in [0,1]:
                name=f'raw{int(external)}_h5trim{trim}';actual[name]=solve(84,transported(pairs,trim),paths);f=actual[name]
                print(name,f['status'],f['allowed_triples'],f['nodes'],round(f['seconds'],3),flush=True)
    paths=[corpus,HERE/'PLAN.md',HERE/'run.py',HERE/'prototype.py',HERE/'tiny.json',HERE/'inputs.json',dep]
    rec=dict(preflight=checks,sources=sourcefits,gate=gate,actual=actual,seconds=time.monotonic()-begin,hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in paths})
    (HERE/'result.json').write_text(json.dumps(rec,indent=2)+'\n');print('DONE',round(rec['seconds'],3),flush=True)
if __name__=='__main__':main()
