"""Last 30/11 stride: synchronize common histories and prune occupied slot pairs."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json,random
from naugam_full_domains import ALL,step
from naugam_chart_root_branch import pick,positions
from naugam_chart_shared_prefix import trie,plant
from naugam_chart_common_root import matching

def check(rows,heads,pins):
    tree=trie(rows)
    states=[[ALL]*83 for _ in tree]
    edges=[(p,c,q) for p,kids in enumerate(tree) for c,q in kids.items()]
    for p,c,q in edges:states[p][c]&=heads
    for c,h in pins.items():states[0][c]&=1<<h
    for _ in range(14):
        before=sum(x.bit_count() for st in states for x in st)
        for sweep in (edges,reversed(edges)):
            for p,c,q in sweep:
                if not step(states[p],states[q],c,30,11):return None
        for st in states:
            reserved={}
            for v in st:
                if v.bit_count()<=2:reserved[v]=reserved.get(v,0)+1
            if any(n>m.bit_count() for m,n in reserved.items()):return None
            tight=[m for m,n in reserved.items() if m.bit_count()==n]
            mask=0
            for m in tight:
                if mask&m:return None
                mask|=m
            if mask:
                for i,v in enumerate(st):
                    if v not in tight:st[i]&=~mask
        if not matching([states[0]])[0]:return None
        if sum(x.bit_count() for st in states for x in st)==before:break
    return states[0]

def probe(args):
    rows,heads,c,h=args
    root=check(rows,heads,{c:h})
    if not root:return h,None
    c2,m=pick(root)
    for x in positions(m):
        if check(rows,heads,{c:h,c2:x}):return h,[c2,x]
    return h,None

if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'naugam_chart_stride_30.json',here/'naugam_chart_shared_prefix.py',here/'naugam_chart_root_branch.py',here/'naugam_full_domains.py',here/'naugam_chart_common_root.py',Path(__file__)]
    panels=list(json.loads(files[0].read_bytes())['full'].values())
    rows=[w[1:] for w in panels]
    pending=[(r['stride'],r['start']) for r in json.loads(files[1].read_bytes())['results'] if r['status']=='open']
    assert pending==[(36,1)]
    slots=[i*36%83 for i in range(27)]
    heads=sum(1<<p for p in slots)
    key=random.Random(20236).sample(range(83),83)
    generated=plant(rows,slots,30,11,random.Random(20236))
    ctrl=check(generated,heads,{})
    assert ctrl and all(ctrl[c]>>h&1 for h,c in enumerate(key))
    root=check(rows,heads,{})
    r=dict(stride=36,start=1)
    if root is None:r['status']='excluded'
    else:
        c,mask=pick(root)
        with ProcessPoolExecutor(max_workers=12) as pool:
            branches=dict(pool.map(probe,[(rows,heads,c,h) for h in positions(mask)]))
        r.update(card=c,branches=branches,status='open' if any(branches.values()) else 'excluded')
    print(r)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=[r],coords='All nine raw[1:end) panels, shared arbitrary deck, free heads at stride36, 27 places; exact occupied-singleton and identical-two-slot Hall pruning at all nodes. Previously exposed.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
