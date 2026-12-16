"""Resolve the last stride and the possibly displaced exceptional read head."""
from triple_contiguous_projection import here,src,catalog,head_shapes,strides
import json,hashlib
from pathlib import Path
from collections import Counter
def run():
    proj=here/'triple_contiguous_projection.json';rec=json.loads(proj.read_bytes())
    items=json.loads(catalog.read_bytes())['placements']
    stats=Counter();positive=[];example=None
    for idx,ss in rec['placements']:
        item=items[idx]
        hs,parts,dirs,reads,ordinary,rare=head_shapes(item)
        for s in ss:
            assert s==41
            ok=True
            for oi,ri in zip(ordinary,rare):
                if oi|ri and not (strides(tuple(sorted(oi|ri)))>>s&1):
                    ok=False
                    if example is None:example=dict(idx=idx,offsets=sorted(oi|ri))
                    break
            if ok:positive.append(idx)
            stats['width41_pass']+=ok
            before=hs[0]
            stats['width42_emitter_moved']+=int(26 in before)
    print(stats,len(positive),example)
    result=dict(counts=stats,positive=positive,example=example,coords=rec['coords'],hashes={
        p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,catalog,proj,Path(__file__))})
    (here/'triple_contiguous_final.json').write_text(json.dumps(result))
if __name__=='__main__':run()
