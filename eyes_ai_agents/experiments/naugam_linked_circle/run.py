import hashlib,itertools,json,random,time
from pathlib import Path
import z3
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PARAM=(83,33,8,41)
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def trie(rows):
    children=[{}];parent=[None];depth=[0];paths={}
    for n,row in rows.items():
        v=0;path=[]
        for c in row:
            if c not in children[v]:
                w=len(children);children[v][c]=w;children.append({});parent.append([v,c]);depth.append(depth[v]+1)
            v=children[v][c];path.append(v)
        paths[n]=path
    return dict(children=children,parent=parent,depth=depth,paths=paths)
def encrypt(rows,key,param):
    p,D,S,K=param;out={}
    for n,word in rows.items():
        deck=list(key);ct=[]
        for i in word:
            assert 0<=i<K;ct.append(deck[i]);j=(i+D)%p;deck[i],deck[j]=deck[j],deck[i]
            if S:deck=deck[-S:]+deck[:-S]
        out[n]=ct
    return out
def decode(rows,key,param):
    p,D,S,K=param;out={}
    for n,row in rows.items():
        deck=list(key);heads=[]
        for c in row:
            i=deck.index(c)
            if i>=K:return None
            heads.append(i);j=(i+D)%p;deck[i],deck[j]=deck[j],deck[i]
            if S:deck=deck[-S:]+deck[:-S]
        out[n]=heads
    return out
def build(rows,param):
    p,D,S,K=param;w=p.bit_length();bv=lambda x:z3.BitVecVal(x,w);sort=z3.BitVecSort(w);tr=trie(rows)
    solver=z3.SolverFor('QF_ABV');solver.set(threads=16 if p==83 else 1,random_seed=805,max_memory=4096)
    positions=[z3.Array(f'pos{i}',sort,sort)for i in range(len(tr['parent']))]
    nxt=[z3.Array(f'next{i}',sort,sort)for i in range(len(tr['parent']))]
    prv=[z3.Array(f'prev{i}',sort,sort)for i in range(len(tr['parent']))]
    keys=[z3.Select(positions[0],bv(c))for c in range(p)]
    solver.add(z3.Distinct(keys));solver.add(*[z3.ULT(q,bv(p))for q in keys])
    inc=lambda q:z3.If(q==bv(p-1),bv(0),q+bv(1))
    for c in range(p):
        nn,rr=z3.Select(nxt[0],bv(c)),z3.Select(prv[0],bv(c))
        solver.add(z3.ULT(nn,bv(p)),z3.ULT(rr,bv(p)),z3.Select(positions[0],nn)==inc(keys[c]),
                   z3.Select(nxt[0],rr)==bv(c),z3.Select(prv[0],nn)==bv(c))
    heads={}
    for node in range(1,len(tr['parent'])):
        v,c=tr['parent'][node];C=bv(c);P,N,R=positions[v],nxt[v],prv[v]
        a=z3.Select(R,C);b=z3.Select(N,C);d=z3.Select(N,b);q=z3.Select(P,C)
        solver.add(z3.Distinct(a,b,C,d),z3.ULT(a,bv(p)),z3.ULT(b,bv(p)),z3.ULT(d,bv(p)),z3.ULT(q,bv(p)),z3.Select(P,b)==inc(q))
        wide=z3.ZeroExt(w,q);head=z3.URem(wide*z3.BitVecVal(D,2*w)+z3.BitVecVal((tr['depth'][v]*S)%p,2*w),z3.BitVecVal(p,2*w))
        solver.add(z3.ULT(head,z3.BitVecVal(K,2*w)));heads[node]=head
        solver.add(positions[node]==z3.Store(z3.Store(P,C,inc(q)),b,q))
        solver.add(nxt[node]==z3.Store(z3.Store(z3.Store(N,a,b),b,C),C,d))
        solver.add(prv[node]==z3.Store(z3.Store(z3.Store(R,b,a),C,b),d,C))
    return solver,keys,heads,tr
def fit(name,rows,param,seconds):
    start=time.monotonic();solver,keys,heads,tr=build(rows,param);text=solver.sexpr();(HERE/(name+'.smt2')).write_text(text)
    build_seconds=time.monotonic()-start;solver.set(timeout=int(seconds*1000));begin=time.monotonic();status=solver.check()
    rec=dict(name=name,parameter=param,status=str(status),build_seconds=build_seconds,native_seconds=time.monotonic()-begin,
             budget_seconds=seconds,threads=16 if param[0]==83 else 1,statistics=str(solver.statistics()),reason_unknown=solver.reason_unknown()if status==z3.unknown else None,
             formula_sha256=sha(HERE/(name+'.smt2')),nodes=len(tr['parent']),assertions=len(solver.assertions()),rows_sha256=digest(rows),z3_version=z3.get_version_string())
    if status==z3.sat:
        model=solver.model();q=[model.eval(x).as_long()for x in keys];p,D,S,K=param;key=[None]*p
        for c,x in enumerate(q):key[D*x%p]=c
        assert sorted(key)==list(range(p));decoded=decode(rows,key,param);assert decoded is not None
        expected={n:[model.eval(heads[v]).as_long()for v in path]for n,path in tr['paths'].items()};assert decoded==expected
        rec.update(key=key,key_sha256=digest(key),decoded=decoded)
    (HERE/(name+'.json')).write_text(json.dumps(rec,indent=2)+'\n');print(name,rec['status'],round(rec['native_seconds'],3),'build',round(build_seconds,3),flush=True);return rec
def source(payload,seed):
    rng=random.Random(seed);key=rng.sample(range(83),83);tr=trie(payload);chosen={}
    for children in tr['children']:
        draws=rng.sample(range(41),len(children))
        for node,head in zip(children.values(),draws):chosen[node]=head
    inputs={n:[chosen[v]for v in path]for n,path in tr['paths'].items()};ct=encrypt(inputs,key,PARAM)
    assert trie(ct)['paths']==tr['paths']and decode(ct,key,PARAM)==inputs
    cuts={n:4*len(r)//5 for n,r in payload.items()}
    return dict(seed=seed,key=key,inputs=inputs,payload=ct,cuts=cuts,
                coverage=dict(full=len({c for r in ct.values()for c in r}),train=len({c for n,r in ct.items()for c in r[:cuts[n]]}),heads=len({h for n,r in inputs.items()for h in r[:cuts[n]]})),
                key_sha256=digest(key),input_sha256=digest(inputs),payload_sha256=digest(ct))
def recovery(src,rec):
    if rec['status']!='sat':return dict(passed=False,reason='no fitted key')
    rename={};reverse={}
    for n,row in rec['decoded'].items():
        for p,q in zip(src['inputs'][n],row):
            if rename.get(p,q)!=q or reverse.get(q,p)!=p:return dict(passed=False,reason='no consistent training input bijection')
            rename[p]=q;reverse[q]=p
    frozen=digest(rename);predictions={}
    for n,word in src['inputs'].items():
        if any(p not in rename for p in word):return dict(passed=False,reason='unseen source input')
        full=encrypt({n:[rename[p]for p in word]},rec['key'],PARAM)[n];cut=src['cuts'][n]
        predictions[n]=full[cut:]
        if full[cut:]!=src['payload'][n][cut:]:return dict(passed=False,reason='reserved prediction mismatch',rename=rename,rename_sha256=frozen,predictions=predictions)
    assert digest(rename)==frozen
    return dict(passed=True,rename=rename,rename_sha256=frozen,predictions=predictions,reserved=sum(map(len,predictions.values())))
def tiny():
    records=[]
    for p,D,S,K in [(5,1,1,2),(7,2,1,3)]:
        param=(p,D,S,K)
        for j in range(3):
            rng=random.Random(805100+p*10+j);key=rng.sample(range(p),p);word=[rng.randrange(K)for _ in range(24)];rows=encrypt({'A':word,'B':word[:8]+[rng.randrange(K)for _ in range(12)]},key,param)if j<2 else {'A':[0,0]}
            valid=sum(decode(rows,list(k),param)is not None for k in itertools.permutations(range(p)))
            rec=fit(f'tiny{p}_{j}',rows,param,5);assert rec['status']!='unknown'and(rec['status']=='sat')==bool(valid)
            records.append(dict(rows=rows,valid_keys=valid,result=rec))
    return records
def main():
    assert z3.get_version_string()=='5.4.1'
    small=tiny();(HERE/'tiny.json').write_text(json.dumps(small,indent=2)+'\n')
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,full.values()))==1036
    payload={n:r[1:]for n,r in full.items()};cuts={n:4*len(r)//5 for n,r in payload.items()};assert sum(cuts.values())==817
    sources=[source(payload,805000+i)for i in range(2)];(HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n');records=[];gate=True
    for i,src in enumerate(sources):
        coverage=src['coverage'];admitted=coverage['full']==83 and coverage['train']>=82 and coverage['heads']==41
        if not admitted:records.append(dict(source=i,coverage_admitted=False));gate=False;break
        rec=fit(f'source{i}',{n:r[:cuts[n]]for n,r in src['payload'].items()},PARAM,30);check=recovery(src,rec)
        records.append(dict(source=i,coverage_admitted=True,result=rec,recovery=check))
        if not check['passed']:gate=False;break
    actual=[]
    if gate and len(records)==2:
        controls=json.loads((ROOT/'experiments/short_lag_resync_audit/controls.json').read_bytes())
        for name,raw in [('actual',full),('control',controls[0]['full'])]:
            rows={n:r[1:]for n,r in raw.items()};rec=fit(name,{n:r[:cuts[n]]for n,r in rows.items()},PARAM,30)
            if rec['status']=='sat':rec['full_decode']=decode(rows,rec['key'],PARAM);rec['full_payload_compatible']=rec['full_decode']is not None
            actual.append(rec)
    paths=[ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'run.py',HERE/'tiny.json',HERE/'sources.json']
    result=dict(parameter=PARAM,cuts=cuts,training=817,reserved=210,sources=records,source_gate=gate and len(records)==2,actual=actual,
                hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in paths})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('DONE gate',result['source_gate'],flush=True)
if __name__=='__main__':main()
