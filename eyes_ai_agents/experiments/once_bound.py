from once_rank import *
B=Path(__file__)
def bound(data):
    base=0;rows=[]
    for c in range(83):
        groups={k:{i%83 for i,v in enumerate(r) if v==c} for k,r in data.items() if c in r}
        row=[]
        for n in range(len(groups)+1):
            for lost in itertools.combinations(groups,n):
                occ=set().union(*(s for k,s in groups.items() if k not in lost))
                pairs={t for t in occ if (t+1)%83 in occ}
                if len(pairs)>1:continue
                if not pairs:break
                t=next(iter(pairs))
                o=sum(1<<((t-j)%83) for j in occ)
                row.append((c,t,o,lost))
            else:continue
            break
        base+=n
        rows.extend((n-len(lost),c,t,o,lost) for c,t,o,lost in row if len(lost)<n)
    rows.sort(reverse=True)
    # Compatible option sets are cliques. Bit 0 and bit 82 may coexist.
    follow=[]
    for i,(w,c,t,o,_) in enumerate(rows):
        bits=0
        for j in range(i+1,len(rows)):
            _,z,u,p,_=rows[j]
            if z!=c and u!=t and not ((o|p)&((o|p)>>1)):bits|=1<<j
        follow.append(bits)
    peak=0;best=[];calls=0
    def visit(bits,score,path):
        nonlocal peak,best,calls
        calls+=1
        if score>peak:peak=score;best=path
        while bits:
            i=(bits&-bits).bit_length()-1
            if score+bits.bit_count()*rows[i][0]<=peak:break
            visit(bits&follow[i],score+rows[i][0],path+[i])
            bits&=bits-1
    visit((1<<len(rows))-1,0,[])
    return dict(base=base,options=len(rows),calls=calls,saved=peak,cost=base-peak,witness=[rows[i] for i in best])
if __name__=='__main__':
    allres={}
    for n in range(1,10):
        for ks in itertools.combinations(D,n):
            allres[','.join(ks)]=bound({k:D[k]for k in ks})
        print(n,max((v['cost'],k)for k,v in allres.items() if k.count(',')==n-1),flush=True)
    print(bound(D))
    files=[Z,C,B,Z.with_name('fresh_clock.py')]
    B.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in files},coordinates='all nonempty panel subsets full raw0, no ties, at most one ordinary double pair',results=allres))+'\n')
