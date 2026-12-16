from branch_phase import *
import random
f=Path(__file__)
copies=[('W1',29,32),('W1',58,62),('E2',34,37),('E2',70,72)]
N=83
def move(d,s,h,p):
    d[h],d[p]=d[p],d[h]
    return d[-s:]+d[:-s]
def attempt(s,rng):
    # start just after input 0, in pre-rotation slot names
    h0=rng.randrange(37)
    a=list(range(83));d=a[-s:]+a[:-s]
    seen={h0};slots={D['W1'][38]:h0};seq=[h0]
    for j in range(1,25):
        c=D['W1'][32+j]
        if c in slots:
            h=d.index(slots[c])
            if h>=37:return
        else:
            h=rng.randrange(37)
            if d[h]in seen:return
            slots[c]=d[h];seen.add(d[h])
        d=move(d,s,h,seq[-1]);seq.append(h)
    return seq,seen
def trace(s,seq,prev):
    d=list(range(83));reads=[];states=[]
    for h in seq:
        states.append(d[:]);reads.append(d[h]);d=move(d,s,h,prev);prev=h
    return reads,states
def complete(s,seq,seen,rng):
    found=[]
    for k,i,j in copies:
        ct=D[k][i:j+25]
        for _ in range(250):
            before=[rng.randrange(37)for t in range(j-i)]
            if j-i>=3:
                delta=((j-i-1)*s)%83
                before[0]=rng.randrange(37-delta) if delta<37 else rng.randrange(83-delta,37)
                before[-1]=(before[0]+delta)%83
            if before[-1]in seen:continue
            pp=rng.randrange(37)
            tape=before+seq
            r,st=trace(s,tape,pp)
            byslot=dict(zip(r,ct))
            if len(byslot)!=len(set(ct))or any(byslot[x]!=c for x,c in zip(r,ct)):continue
            free=sorted(set(range(83))-set(ct))
            deck=[byslot[q] if q in byslot else free.pop()for q in range(83)]
            found.append(dict(panel=k,start=i,shared=j,deck=deck,previous=pp,inputs=tape))
            break
        else:return
    return found
def search(s):
    rng=random.Random(2236+s);counter=0
    for t in range(200000):
        ret=attempt(s,rng)
        if ret:
            counter+=1
            q=complete(s,*ret,rng)
            if q:return dict(attempts=t+1,matched=counter,key=q)
    return dict(attempts=200000,matched=counter)
if __name__=='__main__':
    data={}
    for s in (37,38,39):
        r=search(s);data[s]=r;print(s,r['attempts'],r['matched'],'key'in r,flush=True)
    f.with_suffix('.json').write_text(json.dumps(data))

