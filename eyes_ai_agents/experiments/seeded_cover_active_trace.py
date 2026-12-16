import ast,itertools,json,random,subprocess,sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from pair_seed_calendar import rng,shuffled

HERE=Path(__file__).parent
SRC=HERE.parent/'data/corpus.json'
PILOT=HERE/'seeded_cover_bigrams_prefix.json'
COVERS=HERE/'seeded_cover_missing_bigrams.json'


def decode(panels,root,rows,tab):
    for p in panels:
        d=root.copy()
        for v in p:
            h=d.index(v);c=tab[h]
            if c<0:return False
            prev=d.copy()
            for i,j in enumerate(rows[c]):d[j]=prev[i]
    return True


def call(exe,panels,root,rows,k,budget,cap):
    n=len(root)
    lines=[[n,k,budget,len(panels)],*rows,root,*[[len(p),*p] for p in panels]]
    data=''.join(' '.join(map(str,line))+'\n' for line in lines)
    r=subprocess.run([exe,str(cap)],input=data,text=True,capture_output=True,check=True)
    s,nodes,*t=map(int,r.stdout.split())
    if s==1:
        assert sum(c>=0 for c in t)==k
        assert sum(t[rows[c][h]]>=0 for h,c in enumerate(t) if c>=0)<=budget
        assert decode(panels,root,rows,t)
    return dict(status={-1:'unknown',0:'no',1:'fit'}[s],nodes=nodes,table=t)


def gates(exe):
    pr=random.Random(2041);small=Counter()
    for _ in range(96):
        n=6;k=pr.randrange(2,6);b=pr.randrange(3)
        rows=[pr.sample(range(n),n) for j in range(3)]
        root=pr.sample(range(n),n)
        panels=[[pr.randrange(n) for _ in range(pr.randrange(1,8))] for j in range(pr.randrange(1,5))]
        found=False
        for heads in itertools.combinations(range(n),k):
            for cls in itertools.product(range(3),repeat=k):
                t=[-1]*n
                for h,c in zip(heads,cls):t[h]=c
                if sum(t[rows[c][h]]>=0 for h,c in zip(heads,cls))<=b and decode(panels,root,rows,t):
                    found=True;break
            if found:break
        sol=call(exe,panels,root,rows,k,b,200000)
        assert sol['status']==('fit' if found else 'no')
        small[sol['status']]+=1
    seed,r=next((int(s),info['any2']) for s,info in json.loads(COVERS.read_bytes())['results'].items() if 'any2' in info)
    stream=rng(seed);rows=[shuffled(83,stream) for j in range(3)];root=shuffled(83,stream)
    t={int(h):c for h,c in r['classes'].items()};panels=[]
    for shape in json.loads(SRC.read_bytes())['full'].values():
        deck=root.copy();out=[]
        for _ in shape:
            h=pr.choice(list(t));out.append(deck[h]);prev=deck.copy()
            for i,j in enumerate(rows[t[h]]):deck[j]=prev[i]
        panels.append(out)
    full=call(exe,panels,root,rows,60,2,20000000)
    print('gates',dict(small),full['status'],full['nodes'],flush=True)
    return dict(small=small,full=full,seed=seed,control_hash=sha256(json.dumps(panels).encode()).hexdigest())


if __name__=='__main__':
    exe=Path(sys.argv[1]).resolve();oracle=gates(exe)
    prior=json.loads(PILOT.read_bytes())['results'];p=json.loads(SRC.read_bytes())['full']
    def job(key):
        seed,mode,skip=ast.literal_eval(key);stream=rng(seed);rows=[shuffled(83,stream) for j in range(3)]
        root=list(range(83)) if mode=='identity' else shuffled(83,stream)
        return key,call(exe,[r[skip:] for r in p.values()],root,rows,60,2,10000000)
    with ThreadPoolExecutor(12) as pool:
        out=dict(pool.map(job,[k for k,r in prior.items() if r['status']=='yes']))
    print(Counter(r['status'] for r in out.values()),max(r['nodes'] for r in out.values()))
    report=dict(results=out,gates=oracle,control_rng=2041,scope='Raw0/raw1 nine previously exposed panels; N2040 remaining 34 shared start/seed configurations, 60 distinct heads and at most two dangerous input pairs. 10M nodes each. Unknown means unresolved.',
                hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (SRC,PILOT,COVERS,HERE/'pair_seed_calendar.py',Path(__file__),Path(__file__).with_suffix('.c'),exe)})
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=1))
