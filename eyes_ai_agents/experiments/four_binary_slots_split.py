from four_binary_slots import *
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__)
source=P.with_name('four_binary_slots.json')
first=json.loads(source.read_text())['keys'][0]
def part(i):
    events.add(('E1',55))
    start=build(56)
    res=[]
    for j in range(i+1,83):
        p=first['perm'].copy()
        p[i],p[j]=p[j],p[i]
        a,n=fit(start,p,500)
        if not isinstance(a,list):
            assert a!='unknown'
            continue
        row=dict(swap=[i,j],deepest=56,ends=Counter(),uncertain=[],wins=[])
        def walk(t,ev):
            for flag in [0,1]:
                if flag:events.add(('E1',t))
                path=ev+[t] if flag else ev
                a,n=fit(build(t+1),p,5000)
                if isinstance(a,list):
                    if t+1>row['deepest']:
                        row.update(deepest=t+1,witness=replay(a,p,t+1),path=path)
                    if t==66:
                        assert path
                        row['wins'].append(path)
                    else:walk(t+1,path)
                else:
                    row['ends'][t]+=1
                    if a=='unknown':row['uncertain'].append([t,path])
                if flag:events.remove(('E1',t))
        walk(56,[])
        res.append(row)
    return res
if __name__=='__main__':
    with ProcessPoolExecutor(8) as pool:
        out=[x for r in pool.map(part,range(82)) for x in r]
    assert len(out)==29
    print(Counter(r['deepest'] for r in out),sum(len(r['wins']) for r in out),sum(len(r['uncertain']) for r in out))
    files=[P,src,keyfile,source,P.with_name('four_binary_slots.py')]
    P.with_suffix('.json').write_text(json.dumps(dict(records=out,coordinates='raw zero-based header inclusive. shared at 25, E1 end 67 exclusive',hashes={f.name:sha256(f.read_bytes()).hexdigest() for f in files})))
