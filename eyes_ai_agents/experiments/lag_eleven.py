from branch_phase import *
import random
f=Path(__file__)
def move(deck,h,p,A):
    z=[None]*83
    for i,c in enumerate(deck):
        z[A[p if i==h else h if i==p else i]]=c
    return z
def symbolic(start,pt,prev,A):
    deck=list(range(83));out={}
    for t,h in enumerate(pt,start):
        out[t]=deck[h]
        deck=move(deck,h,prev,A);prev=h
    return out,deck
def fill(start,pt,prev,A,labels,k,req):
    out,d=symbolic(start,pt,prev,A)
    for t,v in out.items():
        if labels.setdefault(v,req.get((k,t),D[k][t]))!=req.get((k,t),D[k][t]):return False
    return len(set(labels.values()))==len(labels)
def finish(z):
    rest=sorted(set(range(83))-set(z.values()))
    return [z[i] if i in z else rest.pop()for i in range(83)]
def verify(r):
    s=r['s'];u=r['w'];v=r['late'];a=r['e'];prev=r['p']
    A=[(i+s)%83 for i in range(83)]
    def go(d,base,k,pt,p):
        assert sorted(d)==list(range(83))
        states={}
        for i,h in enumerate(pt,base):
            assert h in range(37) and p in range(37)
            states[i]=d[:]
            assert d[h]==(11 if r['change'] and k=='W1'and i==31 else D[k][i])
            d[h],d[p]=d[p],d[h]
            d=d[-s:]+d[:-s];p=h
        return states
    w=go(r['entry'][:],25,'W1',u,prev)
    e=go(r['entry'][:],25,'E2',a,prev)
    late=go(r['late_entry'][:],58,'W1',v,r['lprev'])
    assert u[-6:]==v[-6:]
    assert w[25][prev]==52 and w[29][u[3]]==11
    assert v[3]==(v[0]+3*s)%83
    if r['change']:
        assert u[-7:]==v[-7:] and u[6]==(u[4]+2*s)%83
    else:assert v[4]==(u[4]+2*s)%83 and u[7]!=v[4]
def fit(s,change,seed):
    rng=random.Random(seed)
    H=range(37);A=[(i+s)%83 for i in range(83)]
    low=[h for h in H if (h+3*s)%83<37]
    high=[h for h in H if (h+2*s)%83<37]
    draw=lambda:rng.randrange(37)
    for t in range(20000):
        p=draw();lp=draw()
        h25=rng.choice(low);e25=rng.choice(high);h29=rng.choice(high);h58=rng.choice(low)
        x=(h29+2*s)%83
        w=[h25,draw(),draw(),(h25+3*s)%83,h29,draw(),x if change else draw(),draw()]
        v=[h58,draw(),draw(),(h58+3*s)%83,w[7]if change else x]
        e=[e25,draw(),(e25+2*s)%83]
        if len({p,h25,e25})<3:continue
        common=[draw()for _ in range(5)]
        w+=common;v+=common
        wo,d=symbolic(25,w,p,A);vo,z=symbolic(58,v,lp,A)
        last=d.index(wo[30])
        if last>=37 or last!=z.index(vo[59]):continue
        w.append(last);v.append(last)
        b={};c={}
        req={('W1',31):11}if change else {}
        if fill(25,w,p,A,b,'W1',req) and fill(25,e,p,A,b,'E2',req)and fill(58,v,lp,A,c,'W1',req):
            result=dict(s=s,change=change,p=p,lprev=lp,w=w,e=e,late=v,entry=finish(b),late_entry=finish(c),attempts=t+1)
            verify(result);return result
    raise ValueError((s,change))
def main():
    from lag_origin import pairs
    assert D['W1'][1:25]==D['E2'][1:25]
    assert [D['W1'][i] for i in [25,26,28,29,30,31,32,33,38,59,62,63,68]]==[29,11,52,81,21,19,0,25,21,64,73,23,64]
    assert D['E2'][25]==69 and D['E2'][27]==52
    samples=[];trials=[]
    for s in (37,38,39):
        for c in (True,False):
            for seed in range(2237,2253):
                result=fit(s,c,seed)
                trials.append(result['attempts'])
                if seed==2237:samples.append(result)
    # Independent first-read proof, no ties
    U=json.loads(f.with_name('lag_repair.json').read_bytes())['W1']['inputs'][3:28]
    assert (U[1],U[8])==(30,23)
    q=pairs(38);assert (8,23,1,30)in q
    def possible(k,end,h):
        x=(h-38*(end-25))%83
        times=[t for t in range(25,end+1) if (x+38*(t-25))%83<37]
        labels=[D[k][t]for t in times]
        assert len(labels)==len(set(labels))
        return x,labels
    x,a=possible('W1',40,23);y,b=possible('E2',38,30)
    assert x==y==34 and not set(a)&set(b)
    print(len(trials),max(trials),x,a,b)
    out=dict(coordinates='raw zero-based header-inclusive half-open, W1[25,39), E2[25,28), free W1[58,69)',controls=len(trials),max_attempts=max(trials),examples=samples,origin=dict(slot=x,W1=a,E2=b))
    files=[f,C]+[f.with_name(n)for n in ['lag_origin.py','lag_repair.json','lag_fork.py','lag_slot.py','branch_phase.py','branch_min.py']]
    out['hashes']={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in files}
    out['example_hash']=hashlib.sha256(json.dumps(samples,sort_keys=True).encode()).hexdigest()
    f.with_suffix('.json').write_text(json.dumps(out,indent=1))
if __name__=='__main__':main()
