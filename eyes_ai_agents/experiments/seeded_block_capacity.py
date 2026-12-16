import hashlib
import json
from collections import Counter
from pathlib import Path
from crib_seed_unknown_classes import rows_for

HERE=Path(__file__).resolve().parent


def bounds(read,base,offset):
    block={(offset+j)%83 for j in range(16)}
    entries=len(block&read)
    exits=sum(base[h] not in read for h in block)
    assert exits or not entries
    return entries,exits,max(1,(entries+exits-1)//exits) if exits else 1


def main():
    source=HERE.parent/'data/corpus.json'
    layout=HERE/'seeded_block_head_witness.json'
    tagfile=HERE/'seeded_block_returns.json'
    core=HERE/'seeded_block_perm_cover.json'
    forced={(s,o):{h for h,t in enumerate(tags) if t==1} for s,o,tags in json.loads(tagfile.read_bytes())['passed']}
    allcases={};frozen=Counter();mandatory=Counter()
    for s,o,heads in json.loads(layout.read_bytes())['witnesses']:
        _,base=rows_for(s)
        a=bounds(set(heads),base,o);b=bounds(forced[s,o],base,o)
        assert b[2]<=a[2]
        frozen[a[2]]+=1;mandatory[b[2]]+=1;allcases[s,o]=[s,o,a,b]
    for r in json.loads(core.read_bytes())['records']:
        v=allcases[r['seed'],r['offset']][2][2]
        assert r['free_cover'] and r['guard_cover']==(v<=2)
        assert (r['core'] is None)==(v<=2)
    paths=[source,layout,tagfile,core,Path(__file__),HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=list(allcases.values()),frozen=frozen,mandatory=mandatory,coords='raw0 nine shared-entry panels preexposed; counts include one move minimum',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))
    print('frozen',sorted(frozen.items()),'mandatory',sorted(mandatory.items()))
    print('example',max(allcases.values(),key=lambda x:x[2][2]))


if __name__=='__main__':main()
