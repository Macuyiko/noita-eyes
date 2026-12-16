import itertools,json
from completions import HERE

def after(deck,z,u):
    d=deck.copy();h=2*u+1;t=h+1;s=z[u]
    d[h],d[t],d[s]=deck[s],deck[h],deck[t]
    return d

def main():
    counts={};examples={}
    for k in [3,4,5]:
        heads=list(range(1,2*k,2));initial=list(range(2*k+1))
        for chart in itertools.product(*(range(2*u+1) for u in range(k))):
            first=[after(initial,chart,u) for u in range(k)]
            for u,d in enumerate(first):
                assert set(d[1::2]) & set(heads)==set(heads)-{heads[u]}
            for headers in itertools.combinations(range(k),3):
                taken={heads[u] for u in headers}
                choices=set.intersection(*(set(first[u][1::2]) for u in headers))-taken
                for second in choices:
                    p=[(first[u].index(second)-1)//2 for u in headers]
                    nonrepeat={v for u,v in zip(headers,p) if u!=v}
                    assert len(nonrepeat)<=1
                    repeated=sum(u==v for u,v in zip(headers,p))
                    if second not in heads:assert repeated>=len(headers)-1
                    following=[after(first[u],chart,v) for u,v in zip(headers,p)]
                    thirds=set.intersection(*(set(d[1::2]) for d in following))-taken-{second}
                    for third in thirds:
                        assert second in heads or third in heads
                        key=f'{second in heads},{third in heads}'
                        counts[key]=counts.get(key,0)+1
                        examples.setdefault(key,dict(chart=chart,headers=headers,second=second,third=third,codes=p))
    (HERE/'opening.json').write_text(json.dumps(dict(counts=counts,examples=examples),indent=2))
    print(counts)
if __name__=='__main__':main()
