from once_rank import *
B=Path(__file__)
def palette(data):
    base=[];rows=[];free=[]
    for c in range(83):
        groups={k:{i%83 for i,v in enumerate(r) if v==c} for k,r in data.items() if c in r}
        row=[];feasible=set()
        for n in range(len(groups)+1):
            for lost in itertools.combinations(groups,n):
                occ=set().union(*(s for k,s in groups.items() if k not in lost))
                pairs={t for t in occ if (t+1)%83 in occ}
                if len(pairs)>1:continue
                if pairs:ticks=pairs
                else:ticks=range(83)
                for t in ticks:
                    o=sum(1<<((t-j)%83) for j in occ)
                    if pairs:row.append((c,t,o,lost))
                    feasible.add((t,o))
            if any(not (o&1 and o>>82) for t,o in feasible):break
        base.append(n)
        free.append((c,sorted(feasible)))
        rows.extend((n-len(lost),c,t,o,lost) for c,t,o,lost in row if len(lost)<n)
    free.sort(key=lambda x:len(x[1]))
    rows.sort(reverse=True)
    follow=[]
    for i,(w,c,t,o,_) in enumerate(rows):
        bits=0
        for j in range(i+1,len(rows)):
            _,z,u,p,_=rows[j]
            if z!=c and u!=t and not ((o|p)&((o|p)>>1)):bits|=1<<j
        follow.append(bits)
    peak=0;best=[];calls=0;hist=Counter()
    def visit(bits,score,path,read,ticks,cards):
        nonlocal peak,best,calls
        calls+=1
        if score>=1:
            bad=(read<<1)|(read>>1)
            blocked=[]
            for c,opts in free:
                if c in cards:continue
                if not any(t not in ticks and not (o&bad) for t,o in opts):
                    blocked.append(c)
                    if score-len(blocked)<1:break
            if score-len(blocked)>=1:
                # Each unsupported pair forces an extra loss on one of its two labels.
                domains=[];paired=set()
                for c,opts in free:
                    if c in cards or c in blocked:continue
                    a=[(t,o) for t,o in opts if t not in ticks and not (o&bad)]
                    if len(a)<=20:domains.append((len(a),c,a))
                domains.sort()
                for j,(_,c,a) in enumerate(domains):
                    if c in paired:continue
                    for _,z,b in domains[j+1:]:
                        if z in paired:continue
                        if not any(t!=u and not ((o|p)&((o|p)>>1)) for t,o in a for u,p in b):
                            blocked.append((c,z))
                            paired.update([c,z])
                            break
                    if score-len(blocked)<1:break
            if score-len(blocked)>=1:
                def feasible(ds,r,m):
                    if not ds:return True
                    i=min(range(len(ds)),key=lambda i:len(ds[i][2]))
                    for t,o in ds[i][2]:
                        if t in m or r&o:continue
                        b=r|(o>>1)|(o<<1)
                        tail=[(0,c,[(u,q) for u,q in a if u!=t and not(q&b)]) for j,(_,c,a) in enumerate(ds) if i!=j]
                        if feasible(tail,b,m|{t}):return True
                    return False
                others=[(c,[(t,o) for t,o in opts if t not in ticks and not (o&bad)]) for c,opts in free if c not in cards and c not in paired and c not in blocked]
                tail=sorted((len(a),c,a) for c,a in others)
                if not feasible(tail[:16],bad,ticks):blocked.append(tuple(c for _,c,a in tail[:16]))
            hist[score,len(blocked)]+=1
            if score-len(blocked)>peak:peak=score-len(blocked);best=(path,blocked)
        while bits:
            i=(bits&-bits).bit_length()-1
            if score+bits.bit_count()*rows[i][0]<1:break
            w,c,t,o,_=rows[i]
            visit(bits&follow[i],score+w,path+[i],read|o,ticks|{t},cards|{c})
            bits&=bits-1
    visit((1<<len(rows))-1,0,[],0,set(),set())
    return dict(base=sum(base),options=len(rows),calls=calls,saved=max(0,peak),cost=sum(base)-max(0,peak),peak=peak,hist=sorted(hist.items()),best=best)
if __name__=='__main__':
    r=palette(D);print(r,flush=True)
    files=[Z,C,B,Z.with_name('fresh_clock.py')]
    B.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in files},coordinates='nine full raw0 no ties one ordinary double pair',results=r))+'\n')
