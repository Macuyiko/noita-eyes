from four_binary_slots import *
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__)
def mask(x):
    p=x['perm'];m=build(50)
    # Slot zero is allowed at 50 as well. Test both classifications.
    good=[];pending=[];actual=[]
    for c in R:
        for tri in [False,True]:
            groups,graph,stages,links=m
            groups[c].append((len(stages),19,tri))
            a,n=fit(m,p,3000)
            groups[c].pop()
            if isinstance(a,list):
                z=a
                for t in range(25,50):
                    h=z.index(data['E1'][t])
                    z=z[1:]+z[:1] if h else [z[i] for i in p]
                assert (z.index(c)==0)==tri
                w=replay(a,p,50)
                good.append(c)
                if c==72:
                    assert w.get('fail',[100])[0]>50
                    actual.append(w)
                break
            if a=='unknown':pending.append((c,tri))
    return dict(swap=x['swap'],possible=good,pending=pending,actual=actual)
if __name__=='__main__':
    source=P.with_name('four_binary_slots.json')
    keys=json.loads(source.read_text())['keys']
    with ProcessPoolExecutor(8) as pool:out=list(pool.map(mask,keys))
    union=set().union(*(set(d['possible']) for d in out))
    print(len(union),sorted(set(R)-union),sum(len(d['pending']) for d in out),sum(len(d['actual']) for d in out))
    files=[P,src,keyfile,source,P.with_name('four_binary_slots.py')]
    P.with_suffix('.json').write_text(json.dumps(dict(records=out,union=sorted(union),coordinates='raw zero-based header inclusive. shared at 25, E1[50] masked retrospective',hashes={f.name:sha256(f.read_bytes()).hexdigest() for f in files})))
