"""Bounded branching on common root positions for chart-conditional replay."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json,random
from naugam_full_domains import ALL,step
from naugam_chart_common_root import matching
from naugam_chart_shared_prefix import trie,plant

def filter_tree(rows,heads,fixed,limit=9):
    tree=trie(rows)
    states=[[ALL]*83 for _ in tree]
    edges=[]
    for parent,links in enumerate(tree):
        for c,child in links.items():
            states[parent][c]&=heads
            edges.append((parent,c,child))
    for c,h in fixed.items():states[0][c]&=1<<h
    for _ in range(limit):
        before=sum(x.bit_count() for st in states for x in st)
        for sweep in (edges,reversed(edges)):
            for parent,c,child in sweep:
                if not step(states[parent],states[child],c,33,8):return None
        for st in states:
            forced=0
            for v in st:
                if v==0:return None
                if v&(v-1)==0:
                    if forced&v:return None
                    forced|=v
            if forced:
                for j,v in enumerate(st):
                    if v&(v-1):st[j]&=~forced
        if not matching([states[0]])[0]:return None
        if sum(x.bit_count() for st in states for x in st)==before:break
    return states[0]

def pick(root):return min((mask.bit_count(),c,mask) for c,mask in enumerate(root) if mask.bit_count()>1)[1:]
def positions(mask):return [i for i in range(83) if mask>>i&1]
def branch(args):
    rows,heads,card,h=args
    root=filter_tree(rows,heads,{card:h})
    if root is None:return h,None
    c,m=pick(root)
    for x in positions(m):
        if filter_tree(rows,heads,{card:h,c:x}) is not None:
            return h,dict(second=c,open=x)
    return h,dict(second=c,all_rejected=positions(m))

def main():
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'naugam_chart_gap_check.json',here/'naugam_chart_common_root.py',here/'naugam_chart_shared_prefix.py',here/'naugam_full_domains.py',Path(__file__)]
    panels=json.loads(files[0].read_bytes())['full']
    rows=[w[:45] for w in panels.values()]
    out=[]
    with ProcessPoolExecutor(max_workers=12) as pool:
        for spec in json.loads(files[1].read_bytes())['results']:
            if spec['d']!=33:continue
            symbols=spec['heads']
            heads=sum(1<<int(i) for i in symbols)
            key=random.Random(20230).sample(range(83),83)
            target=plant(rows,symbols,33,8,random.Random(20230))
            root=filter_tree(target,heads,{})
            assert root and all(root[c]>>h&1 for h,c in enumerate(key))
            c,m=pick(root)
            pinned=filter_tree(target,heads,{c:key.index(c)})
            assert pinned
            c2,m2=pick(pinned)
            assert filter_tree(target,heads,{c:key.index(c),c2:key.index(c2)})
            root=filter_tree(rows,heads,{})
            r=dict(name=spec['chart'],plant_key_sha=sha256(bytes(key)).hexdigest())
            if root is None:r['status']='excluded without branching'
            else:
                card,mask=pick(root)
                checks=dict(pool.map(branch,[(rows,heads,card,h) for h in positions(mask)]))
                r.update(card=card,checks=checks,status='open' if any(v and 'open' in v for v in checks.values()) else 'excluded')
            out.append(r)
            print(r,flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,coords='All nine raw[0:45), D33 right S8, same initial permutation, free plaintext, frozen head sets. Nine sweeps per branch; open branches only necessary. Known synthetic root passes two true pins.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))

if __name__=='__main__':main()
