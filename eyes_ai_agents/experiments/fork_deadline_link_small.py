from fork_deadline_links import *
from itertools import combinations_with_replacement
P=Path(__file__)
def main():
    rng=random.Random(2118)
    source=P.with_name('fork_deadline_links.json')
    x=json.loads(source.read_text())
    w=x['witness'];assert replay(data,w['times'],H,w['root'],w['perm'])==w['used']
    assert (w['root'].index(44)-21)%83==2
    exact=[len([r for r in x['records'] if r[1]==1]),len([r for r in x['records'] if r[1]<0])]
    print('finish',exact[:2],flush=True)
    records=[]
    for size in (41,37):
        tries=0;nodes=0;win=None
        for layout in range(50):
            gaps=sorted(rng.randrange(1,size+1) for j in range(84-2*size))
            h={0}|{2*i+sum(g<=i for g in gaps) for i in range(1,size)}
            assert len(h)==size and max(h)<=82 and all(i-1 not in h for i in h)
            for i in range(30):
                times=[rng.randrange(30,55),rng.randrange(50,76),rng.choice([21,23,28,29,31,32,33,34])]
                dd=[domains(data,k,t,h) for k,t in zip(keys,times)]
                if any(z is None for z in dd):continue
                ok,n,win=physical(data,times,h,dd,1500)
                nodes+=n;tries+=1
                if win:break
            if win:break
        print(size,tries,nodes,win and win['times'],win and len(win['used']),flush=True)
        records.append(dict(size=size,tries=tries,nodes=nodes,layout=sorted(h),witness=win))
    files=[P,source,CORPUS,P.with_name('fork_deadline_links.c'),P.with_name('fork_deadline_links.py')]
    P.with_suffix('.json').write_text(json.dumps(dict(records=records,finish=exact,seed=2118,coordinates='raw zero-based header inclusive. raw1 reset',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':
    threading.stack_size(32*1024*1024)
    with ThreadPoolExecutor(1) as pool:pool.submit(main).result()
