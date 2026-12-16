import concurrent.futures,itertools,json,random,subprocess,sys
from hashlib import sha256
from pathlib import Path
from pair_seed_free_root import chart_for,solve
from pair_seed_reference_check import read
from pair_seed_calendar import SRC,PANEL_ORDER,EDGES,serialize


def native(exe,rows,chart,start,cap):
    payload=serialize([[chart[c] for c in r[start:]] for r in rows])
    out=subprocess.run([exe,str(cap)],input=payload,capture_output=True,check=True)
    s,n,*root=map(int,out.stdout.split())
    if s==1:
        assert sorted(root)==list(range(13)) and all(read(r,start,chart,root)==len(r)-start for r in rows)
    return dict(status={-1:'unknown',0:'unsat',1:'sat'}[s],nodes=n,root=root)


def main():
    exe=Path(sys.argv[1]).resolve();p=json.loads(SRC.read_bytes())['full'];rows=[p[k] for k in PANEL_ORDER]
    baseline=Path(__file__).with_name('pair_seed_free_root.json')
    # Fresh independent arbitrary initial decks, full physical messages.
    rng=random.Random(20382);controls=[]
    for seed in range(8):
        chart=chart_for(seed,seed%2);rotation=rng.sample(range(13),13);obs=[]
        for row in rows:
            deck=rotation.copy();out=[]
            for _ in row:
                if rng.randrange(71)>=66:v=rng.randrange(78,83)
                else:
                    a,b=sorted(rng.sample(range(1,13),2))
                    v=EDGES.index(tuple(sorted((deck[a],deck[b]))))
                    deck[0],deck[a],deck[b]=deck[a],deck[b],deck[0]
                out.append(chart.index(v))
            obs.append(out)
        result=native(exe,obs,chart,0,50000000)
        assert result['status']=='sat'
        controls.append(result)
    def run(case):
        seed,direction,start=case
        return dict(seed=seed,direction=direction,start=start,**native(exe,rows,chart_for(seed,direction),start,50000000))
    cases=list(itertools.product([*range(256),1792547164],range(2),range(2)))
    with concurrent.futures.ThreadPoolExecutor(12) as pool:
        results=list(pool.map(run,cases))
    if baseline.exists():
        before=json.loads(baseline.read_bytes())['results']
        assert all(x['status']=='unknown' or (x['status'],x['nodes'])==(y['status'],y['nodes']) for x,y in zip(before,results,strict=True))
    from collections import Counter
    print(Counter(r['status'] for r in results),'max nodes',max(r['nodes'] for r in results),flush=True)
    out=dict(results=results,controls=controls,plant_seed=20382,scope='Raw0/raw1. Free common reset; 50000000 nodes per case. Complete within cap only.',
             hashes={f.name:sha256(f.read_bytes()).hexdigest() for f in (SRC,Path(__file__),Path(__file__).with_suffix('.c'),Path(__file__).with_name('pair_seed_free_root.py'),exe)})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))

if __name__=='__main__':main()
