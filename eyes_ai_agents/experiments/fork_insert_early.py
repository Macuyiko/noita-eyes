from fork_insert_keys import *
import fork_insert_keys as phys
P=Path(__file__)
def main():
    source=P.with_name('fork_insert_keys.json')
    ref=json.loads(source.read_text())['records'][1]['ties']
    phys.ties=[(tuple(a),tuple(b)) for a,b in ref[:-1]]
    assert len(phys.ties)==35
    rng=random.Random(2122)
    results=[]
    for east in (0,2):
        stats=Counter();key=None
        for it in range(1500):
            times=[len(data['E4']),rng.randrange(21,34),len(data['E5'])]
            times[east]=rng.choice([78,79,80,81,82,83,85,87,88,89,91,92,93,96,99,101,102,103])
            times[2-east]=rng.randrange(21,29)
            if any((times[keys.index(a)]==i)!=(times[keys.index(b)]==j) for (a,i),(b,j) in phys.ties):continue
            gaps=sorted(rng.randrange(1,38) for _ in range(10))
            h={0}|{2*i+sum(g<=i for g in gaps) for i in range(1,37)}
            dd=[domains(data,k,t,h) for k,t in zip(keys,times)]
            if any(z is None for z in dd):stats['empty']+=1;continue
            ok,n,key=physical(data,times,h,dd,1500)
            stats[str(ok)]+=1
            if key:
                key['layout']=sorted(h)
                break
        print(east,stats,key and times,flush=True)
        results.append(dict(east=east,stats=stats,key=key))
    files=[P,source,CORPUS,P.with_name('fork_insert_keys.c'),P.with_name('fork_insert_keys.py')]
    P.with_suffix('.json').write_text(json.dumps(dict(records=results,seed=2122,coordinates='raw zero-based header inclusive. raw1 common reset. E4 W4 E5 length sentinel',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':
    threading.stack_size(32*1024*1024)
    with ThreadPoolExecutor(1) as pool:pool.submit(main).result()
