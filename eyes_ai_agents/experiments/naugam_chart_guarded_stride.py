import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import random
from naugam_chart_root_branch import filter_tree,pick,positions,branch
from naugam_chart_shared_prefix import plant

def main(guarded=True):
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'naugam_chart_root_branch.py',here/'naugam_chart_shared_prefix.py',here/'naugam_full_domains.py',here/'naugam_chart_common_root.py',Path(__file__)]
    panels=list(json.loads(files[0].read_bytes())['full'].values())
    results=[]
    with ProcessPoolExecutor(max_workers=12) as pool:
        for stride in range(1,42):
            slots=sorted({i*stride%83 for i in range(27)})
            is_guarded = not bool(set(slots) & {(i+41)%83 for i in slots})
            if is_guarded != guarded:continue
            heads=sum(1<<p for p in slots)
            for start in (0,1):
                rows=[w[start:start+45] for w in panels]
                key=random.Random(20231).sample(range(83),83)
                generated=plant(rows,slots,33,8,random.Random(20231))
                root=filter_tree(generated,heads,{})
                assert root and all(root[c]>>h&1 for h,c in enumerate(key))
                c,_=pick(root)
                pinned=filter_tree(generated,heads,{c:key.index(c)})
                c2,_=pick(pinned)
                assert filter_tree(generated,heads,{c:key.index(c),c2:key.index(c2)})
                root=filter_tree(rows,heads,{})
                r=dict(stride=stride,start=start)
                if root is None:r['status']='excluded'
                else:
                    c,mask=pick(root)
                    checks=dict(pool.map(branch,[(rows,heads,c,h) for h in positions(mask)]))
                    r.update(card=c,checks=checks,status='open' if any(v and 'open' in v for v in checks.values()) else 'excluded')
                results.append(r);print(stride,start,r['status'],flush=True)
    Path(__file__).with_name('naugam_chart_guarded_stride.json' if guarded else 'naugam_chart_unguarded_stride.json').write_text(json.dumps(dict(results=results,guarded=guarded,coords='All nine raw[start:start+45). Shared arbitrary reset D33 right S8, every translated length27 modular arithmetic progression with double avoidance according to guarded flag, strides +/-1..41 represented by reversal. No plaintext alignment assumed. Two marked root slots; failures exact, open cases unverified. Previously exposed.',plant_key_sha=sha256(bytes(key)).hexdigest(),hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))

if __name__=='__main__':
    import sys
    main('--unguarded' not in sys.argv)

