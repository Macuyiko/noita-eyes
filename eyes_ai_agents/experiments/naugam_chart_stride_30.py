import json, random
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from naugam_full_domains import propagate
from naugam_chart_root_branch import pick,positions
from naugam_chart_shared_prefix import plant

def reduced(rows,d,s,pins):
    value,_=propagate(rows,27,d,s,initial=pins,limit=12)
    return None if value is None else next(iter(value.values()))[0]

def replay_singletons(root,rows,d,s):
    if any(v.bit_count()!=1 for v in root):return None
    deck=[None]*83
    for card,v in enumerate(root):deck[v.bit_length()-1]=card
    if None in deck:return False
    for row in rows.values():
        a=deck.copy()
        for c in row:
            h=a.index(c)
            if h>=27:return False
            j=(h+d)%83
            a[h],a[j]=a[j],a[h];a=a[-s:]+a[:-s]
    return deck

def probe(args):
    rows,d,s,c,h=args
    root=reduced(rows,d,s,{c:h})
    if root is None:return h,None
    replay=replay_singletons(root,rows,d,s)
    if replay is not None:return h,(dict(open=True,deck=replay) if replay else None)
    c2,m=pick(root)
    for x in positions(m):
        if reduced(rows,d,s,{c:h,c2:x}) is not None:return h,dict(second=c2,open=x)
    return h,dict(second=c2,all_rejected=positions(m))

if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'naugam_chart_stride_private.json',here/'naugam_chart_shared_prefix.py',here/'naugam_chart_root_branch.py',here/'naugam_full_domains.py',Path(__file__)]
    panels=json.loads(files[0].read_bytes())['full']
    pending=[r['stride'] for r in json.loads(files[1].read_bytes())['results'] if r['d']==30 and not r['failed']]
    out=[]
    with ProcessPoolExecutor(max_workers=12) as pool:
        for stride in pending:
            scale=pow(stride,-1,83)
            d,s=30*scale%83,11*scale%83
            for start in [0,1]:
                rows={p:w[start:] for p,w in panels.items()}
                key=random.Random(20235).sample(range(83),83)
                generated=dict(zip(rows,plant(list(rows.values()),list(range(27)),d,s,random.Random(20235))))
                root=reduced(generated,d,s,{})
                assert root and all(root[c]>>h&1 for h,c in enumerate(key))
                pins={}
                for _ in range(2):
                    if all(v.bit_count()==1 for v in root):
                        assert replay_singletons(root,generated,d,s)==key
                        break
                    c,_=pick(root);pins[c]=key.index(c)
                    root=reduced(generated,d,s,pins)
                    assert root and all(root[c]>>h&1 for h,c in enumerate(key))
                r=dict(stride=stride,start=start)
                root=reduced(rows,d,s,{})
                if root is None:r['status']='excluded'
                elif (deck:=replay_singletons(root,rows,d,s)) is not None:
                    r.update(status='replayed' if deck else 'excluded',deck=deck)
                else:
                    c,m=pick(root)
                    checks=dict(pool.map(probe,[(rows,d,s,c,h) for h in positions(m)]))
                    r.update(card=c,checks=checks,status='open' if any(v and 'open' in v for v in checks.values()) else 'excluded')
                print(stride,start,r['status'],flush=True);out.append(r)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,coords='All nine raw[start:end) panels, shared arbitrary permutation, 30/11 normalized for five residual stride charts; two root pins, full target exposed.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
