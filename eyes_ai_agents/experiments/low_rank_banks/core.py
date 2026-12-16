"""Exact unit-count propagation and bounded complete bank enumeration."""
LOW=[-4,-3,-2,-1,1,2,3,4]
def events(rows,n,H,order):
    assert len(order)==n-1 and set(order)==set(range(n))-{H};index={v:i for i,v in enumerate(order)};out=[]
    for i,row in enumerate(rows):
        owner={v:index[v] for v in order};top=H;last={}
        for j,c in enumerate(row):
            assert c!=top;token=owner.pop(c);owner[top]=token;top=c
            if token in last:
                mask=sum(1<<v for v,when in last.items() if when>last[token]);out.append((1<<token,mask,mask.bit_count(),i,j))
            last[token]=j
    return out,sorted({e[:3] for e in out})
def rank(bank,event):
    bit,between,d=event[:3];count=(bank&between).bit_count();return -1-count if bank&bit else 1+d-count
def palette(n,pattern):return {v for v in range(1-n,n) if v and (abs(v)>4 or pattern>>LOW.index(v)&1)}
def overlap(mask,lo,hi):return hi>=lo and bool((mask>>lo)&((1<<(hi-lo+1))-1))
def propagate(unique,n,allowed):
    zero=[];one=[]
    for d in range(n-1):
        zero.append(sum(1<<s for s in range(d+1) if 1+d-s in allowed));one.append(sum(1<<s for s in range(d+1) if -1-s in allowed))
    known=1;ones=0;steps=[];passes=0
    def step(i,kind,mask=None,value=None):
        record=dict(constraint=i,kind=kind,known=str(known),ones=str(ones))
        if mask is not None:record.update(mask=str(mask),value=value)
        steps.append(record)
    while True:
        before=known;passes+=1
        for i,(bit,between,d) in enumerate(unique):
            lo=(between&ones).bit_count();unknown=between&~known;u=unknown.bit_count();hi=lo+u
            can0=(not known&bit or not ones&bit) and overlap(zero[d],lo,hi);can1=(not known&bit or bool(ones&bit)) and overlap(one[d],lo,hi)
            if not can0 and not can1:step(i,'conflict');return dict(status='CONFLICT',known=str(known),ones=str(ones),steps=steps,passes=passes)
            if not known&bit and can0!=can1:
                value=int(can1);step(i,'anchor',bit,value);known|=bit
                if value:ones|=bit
            possible=(one[d] if ones&bit else zero[d]) if known&bit else zero[d]|one[d]
            if unknown:
                member0=overlap(possible,lo,hi-1);member1=overlap(possible,lo+1,hi)
                assert member0 or member1
                if member0!=member1:
                    value=int(member1);step(i,'between',unknown,value);known|=unknown
                    if value:ones|=unknown
        if known==before:return dict(status='FIXED_POINT',known=str(known),ones=str(ones),steps=steps,passes=passes)
def enumerate_banks(unique,n,known,ones,allowed,cap,low_pattern=None):
    assert known&1 and not ones&1 and ones&~known==0;unknown=[i for i in range(n-1) if not known>>i&1];assert len(unknown)<=12;accepted=[];evaluated=0
    for code in range(1<<len(unknown)):
        bank=ones|sum(1<<v for i,v in enumerate(unknown) if code>>i&1);support=set();evaluated+=1
        for event in unique:
            z=rank(bank,event)
            if z not in allowed:break
            support.add(z)
            if len(support)>cap:break
        else:
            if low_pattern is not None and sum(1<<i for i,v in enumerate(LOW) if v in support)!=low_pattern:continue
            accepted.append(dict(bank=str(bank),support=sorted(support),cost=len(support)))
    return accepted,evaluated
