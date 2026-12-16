from four_binary_slots import *
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__)
source=P.with_name('four_binary_slots.json')
first=json.loads(source.read_text())['keys'][0]
def part(i):
    events.add(('E1',55))
    models={n:build(n) for n in [51,56]}
    counts=Counter();examples={};unknown=[]
    for j in range(i+1,83):
        p=first['perm'].copy()
        p[i],p[j]=p[j],p[i]
        for end in [51,56]:
            a,n=fit(models[end],p,500)
            if isinstance(a,list):
                k=replay(a,p,end)
                counts[str(end)+'_sat']+=1
                examples.setdefault(end,k|dict(swap=[i,j]))
            else:
                counts[str(end)+'_'+a]+=1
                if a=='unknown':unknown.append([i,j,end])
                else:break
    return counts,examples,unknown
if __name__=='__main__':
    events.add(('E1',55))
    # Windows workers start fresh; initialize their copy too.
    with ProcessPoolExecutor(8) as pool:
        out=list(pool.map(part,range(82)))
    totals=sum((r[0] for r in out),Counter())
    examples={}
    for _,xs,_ in out:
        for i,k in xs.items():examples.setdefault(i,k)
    print(totals,[(i,k['swap'],k.get('fail')) for i,k in examples.items()])
    files=[P,src,keyfile,source,P.with_name('four_binary_slots.py')]
    P.with_suffix('.json').write_text(json.dumps(dict(counts=totals,examples=examples,unknown=[u for r in out for u in r[2]],coordinates='raw zero-based header inclusive. shared at 25, E1 end 51 or 56 exclusive',hashes={f.name:sha256(f.read_bytes()).hexdigest() for f in files})))
