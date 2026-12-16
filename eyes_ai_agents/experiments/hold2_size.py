from hold2_null import *
import ctypes
src=Path(__file__)
dll=src.parents[1]/'tmp'/'hold2_size.dll'
layout=ctypes.CDLL(str(dll)).layout
layout.argtypes=[ctypes.c_char_p,ctypes.c_char_p,ctypes.c_int,ctypes.c_int,ctypes.c_uint32]
def template(rng,rot,dps,tok):
    reads=defaultdict(list);edges=defaultdict(list)
    for (a,b,l,r),dp in zip(windows,dps):
        d=rng.choice([s for s,(k,_)in dp[-1].items() if k==best(dp)])
        bits={(a,2):1,(b,2):1};ed=set()
        for i in reversed(range(l,r)):
            d,e,s=rng.choice(dp[i-l+1][d][1])
            if e:ed.add(i)
            bits[a,i],bits[b,i]=(1,0) if s==-1 else (0,1) if s==1 else (0,0)
        phases={}
        for k in (a,b):
            p=0
            for i in range(1,r):
                phases[k,i]=p
                c=bits.get((k,i),0)
                if i>=2:reads[tok[k,i]].append((p,c))
                p=(p+rot[c])%82
        for i in range(l,r):
            if i in ed:continue
            u,v=tok[a,i],tok[b,i];delta=phases[b,i]-phases[a,i]
            edges[u].append((v,delta));edges[v].append((u,-delta))
    return package(rng,reads,edges)
def package(rng,reads,edges):
    seen=set();comps=[]
    for x in reads:
        if x in seen:continue
        L=[x];q={x:0}
        for u in L:
            for v,d in edges[u]:
                j=(q[u]+d)%82
                if v not in q:q[v]=j;L.append(v)
                if q[v]!=j:return
        if len(set(q.values()))!=len(q):return
        seen.update(q);comps.append(q)
    rng.shuffle(comps);comps.sort(key=lambda q:(len(q),sum(len(reads[x]) for x in q)),reverse=True)
    buf=bytearray([len(comps)])
    req=[]
    for q in comps:
        v=[set(q.values()),set(),set()]
        for x,t in q.items():
            for p,c in reads[x]:v[1+c].add((t-p)%82)
        if v[1]&v[2]:return
        for group in v:buf.append(len(group));buf.extend(sorted(group))
        req.append(v[1:])
    return bytes(buf),comps,req
def reconstruct(rows,tok,item,out,k):
    _,z,rot,(buf,comps,req),_=item
    X={};H={0:rot[0]}
    for i,q in enumerate(comps):
        X.update({t:(v+out[i])%82 for t,v in q.items()})
        for c,group in enumerate(req[i]):
            for h0 in group:assert H.setdefault((h0+out[i])%82,rot[c])==rot[c]
    deck=[None]*83;deck[0]=rows['E1'][1]
    for x,p in X.items():assert deck[p] is None;deck[p]=x
    free=iter(sorted(set(range(83))-set(deck)))
    for i in range(83):
        if deck[i] is None:deck[i]=next(free)
    tapes={};costs=[]
    assert len(H)==k and len(set(H.values()))==2
    for a,b,l,r in windows:
        for name in (a,b):
            d=deck[:];p=0;tapes[name]=[]
            for i in range(1,r):
                j=0 if i==1 else X[tok[name,i]]
                y=(j-p)%82;tapes[name].append(y)
                assert d[j]==rows[name][i]
                d[j],d[82]=d[82],d[j];p=(p+H[y])%82
        costs.append(sum(u!=v for u,v in zip(tapes[a],tapes[b])))
    assert costs[0]<=4 and costs[1]<=8 and set(H)==set(sum(tapes.values(),[]))
    return dict(costs=costs,trial=z,deck=deck,shifts=H,rot=rot,tapes=tapes,key_sha256=digest(bytes(deck+[H.get(i,255) for i in range(82)])))
def work(job,deep=False):
    record,status=job
    m=record['m'];rows=generate(m,record['seed']) if m else real
    assert digest(json.dumps(rows).encode())==record['sha']
    out=dict(m=m,i=record['i'],sha=record['sha'],prior=status)
    if status=='excluded':return out
    tok=trace(rows);h.D=rows
    pools={}
    for n in (2,41,82):
        if any(x>limit for x,limit in zip(record['floors'][str(n)],(4,8))):continue
        for flag in (0,1):
            dps=[paths(*w,tok,'free',n)for w in windows]
            if flag:
                for dp,w in zip(dps,windows):silent(dp,*w)
            pools[n,flag]=dps
    rng=random.Random(225700);schedule=[(17,19)]*64
    budget=2048 if deep else 256
    while len(schedule)<budget:schedule+=rng.sample(pairs+[(1,42),(0,41)],85)
    fits=[]
    for z,rot in enumerate(schedule[:budget]):
        if deep and z>=256 and z%4<2:rot=rot[::-1]
        n=82//math.gcd(82,rot[1]-rot[0])
        if (n,0) not in pools:continue
        t=template(random.Random(225710+z),rot,pools[n,z%2],tok)
        if not t:continue
        pos=ctypes.create_string_buffer(83)
        size=layout(t[0],pos,0,0,225800+z*2)
        if size<99:fits.append((size,z,rot,t,pos.raw))
    if not fits:return out
    fits.sort();winner=99
    for j in range(32 if deep else 16):
        item=fits[j%len(fits)]
        pos=ctypes.create_string_buffer(item[-1])
        size=layout(item[3][0],pos,1,4096 if deep else 2048,226000+j*2)
        if size<winner:
            winner=size;w=reconstruct(rows,tok,item,pos.raw,size)
    return dict(out,size=winner,greedy=fits[0][0],fits=len(fits),w=w)
if __name__=='__main__':
    records=list(map(json.loads,src.with_name('hold2_null.jsonl').read_text().splitlines()))
    statuses=json.loads(src.with_name('hold2_null_audit.json').read_bytes())['status']
    assert len(records)==len(statuses)==1001
    with ProcessPoolExecutor(max_workers=10)as ex,src.with_suffix('.jsonl').open('w')as stream:
        for i,r in enumerate(ex.map(work,zip(records,statuses))):
            print(json.dumps(r),file=stream,flush=True)
            if i%100==0:print(i,r.get('size'),flush=True)
