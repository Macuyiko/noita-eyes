from lag_chain import *
file=Path(__file__)
def plant(seed):
    rows,deck,a=simulate(1,{0},2239+seed,1)
    mult=swaps=0
    for k in rows:
        d=deck[:];cnt=Counter()
        for t in range(1,40):
            h=a[k,t];c=d[h]
            assert c==rows[k][t]
            mult+=int(cnt[c]>=2)
            cnt[c]=0
            if t>1 and h==0 and sum(D[k][1:t+1])%3:
                p=a[k,t-1]
                if p:cnt[d[p]]+=1;swaps+=1
                d[p],d[h]=d[h],d[p]
            d=d[-1:]+d[:-1]
    s,H,P,E,R=encode(plant=seed)
    for k in rows:
        for t in range(2,40):
            e=E[P[k][t][0]]
            s.add_clause([e if a[k,t]==0 and sum(D[k][1:t+1])%3 else -e])
    s.conf_budget(10000)
    assert s.solve_limited()is True
    s.delete()
    return [seed,swaps,mult,hashlib.sha256(bytes(deck)).hexdigest()]
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=4)as ex:tests=list(ex.map(plant,range(201,213)))
    print(tests)
    file.with_suffix('.json').write_text(json.dumps(tests))
