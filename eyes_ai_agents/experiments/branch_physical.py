from branch_cut import *
p=json.loads(F.with_suffix('.json').read_text())
ix={}
for i,e in enumerate(cases):
    m=tuple(sorted((k,t) for k,t in e if k!='E1'))
    if m in ix:assert p[str(ix[m])]==p[str(i)]
    ix[m]=i
rs={k:v for k,v in rows.items() if k!='E1'}
def encode(e,d,pairs):
    hist={():0};events=[];reads={};links=[]
    for k,r in d.items():
        past=()
        for t,c in enumerate(r):
            b=int((k,t+25)in e)
            reads[k,t+25]=(c,hist[past],t%83,b)
            if b:
                after=past+(t,)
                if after not in hist:
                    hist[after]=len(hist);events.append((hist[past],t%83))
                past=after
    for a,b in trim():
        if a in reads:links.append(reads[a][:3]+reads[b][:3])
    return '\n'.join([' '.join(map(str,map(len,(reads,links,events,pairs))))]+[' '.join(map(str,x))for x in [*reads.values(),*links,*events]]+[' '.join(pair.split(',')[1:]) for pair in pairs])
def plant(rng,e):
    while True:
        s=rng.randrange(1,83)
        a,b=sorted(rng.sample(range(1,83),2))
        u,v=sorted([s*a%83,s*b%83]);l,r=83-v,u
        h=rng.randrange(83)
        dest=(h+s+(r if h<l else -l if h<l+r else 0))%83
        if dest!=h:break
    avail=[h];off={dest}
    for x in rng.sample(range(83),83):
        if x not in off and x not in avail and (x+s)%83 not in avail:
            avail.append(x);off.add((x+s)%83)
    slots={z:rng.choice(avail[1:])for z in sorted(set(T.values()))}
    base=rng.sample(range(83),83);d={}
    for k,row in rows.items():
        state=base[:];d[k]=[]
        for t in range(25,len(row)+25):
            event=(k,t)in e
            d[k].append(state[h if event else slots[T[k,t]]])
            if event:state=state[l:l+r]+state[:l]+state[l+r:]
            state=state[-s:]+state[:-s]
    return d,(0,a,b),f'{s},{l},{r}',sha([base,h,sorted(slots.items()),s,l,r])
if __name__=='__main__':
    rng=random.Random(2226);test=[];early=[];keys=[]
    for i in ix.values():
        d,tr,k,digest=plant(rng,cases[i])
        early.append(offset(graph(cases[i],d),tr))
        test.append(encode(cases[i],d,[','.join(map(str,tr))]))
        keys.append((k,digest,tr))
    assert all(k in x for (k,_,_),x in zip(keys,batch(test,'physical')))
    assert all(','.join(map(str,tr))in x for (_,_,tr),x in zip(keys,batch(early)))
    print('passed',len(test),flush=True)
    ii=list(ix.values());n=0;ok={}
    for start in range(0,len(ii),64):
        block=ii[start:start+64]
        out=batch([encode(cases[i],rs,p[str(i)]) for i in block],'physical')
        for i,x in zip(block,out):
            if x:ok[i]=x
            n+=82*len(p[str(i)])+len({a for y in p[str(i)]for a in y.split(',')[1:]})
        print(start,n,len(ok),sum(map(len,ok.values())),flush=True)
    f=Path(__file__)
    files=[C,J,F,F.with_suffix('.json'),f]+[f.with_name(s) for s in 'branch_physical.cpp phrase_offset.cpp branch_phase.py branch_extend.py'.split()]
    f.with_suffix('.json').write_text(json.dumps(dict(idx=ii,ok=ok,count=n,keys=keys,coordinates='raw zero-based [25,end) W1 E2, first filter also E1',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in files})))
