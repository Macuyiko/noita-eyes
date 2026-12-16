"""Shorten the four-label contradiction without changing the cut coordinates."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from naugam_header_cut_certificate import groups,small_sat,independent

if __name__=='__main__':
    base=Path(__file__).with_name('naugam_header_cut_certificate.json')
    labels=json.loads(base.read_bytes())['core']
    pairs=list(combinations(sorted(labels),2))
    src=Path(__file__).resolve().parents[1]/'data/corpus.json'
    full=json.loads(src.read_bytes())['full']
    names=list(full)
    cuts=[25*(r[0]-full[names[0]][0])%83 for r in full.values()]
    def test(lengths):
        rows=[full[n][1:L+1] for n,L in zip(names,lengths)]
        matrices=dict(groups(rows,cuts,pairs))
        return small_sat(labels,matrices)
    low,high=0,max(map(len,full.values()))-1
    while high-low>1:
        mid=(low+high)//2
        if test([mid]*9): low=mid
        else: high=mid
    lengths=[min(high,len(full[n])-1) for n in names]
    for i in reversed(range(9)):
        saved=lengths[i]
        lengths[i]=0
        if test(lengths):
            lo,hi=0,saved
            while hi-lo>1:
                mid=(lo+hi)//2
                lengths[i]=mid
                if test(lengths): lo=mid
                else: hi=mid
            lengths[i]=hi
    rows=[full[n][1:L+1] for n,L in zip(names,lengths)]
    independent_matrices={(a,b):independent(rows,cuts,a,b) for a,b in pairs}
    assert not small_sat(labels,independent_matrices)
    print(high,dict(zip(names,lengths)))
    paths=(src,base,Path(__file__),Path(__file__).with_name('naugam_header_cut_certificate.py'))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(prefix_lengths=dict(zip(names,lengths)),
        first_uniform_depth=high,last_satisfiable_uniform_depth=low,labels=labels,cuts=cuts,
        coordinates='Body prefix length L means raw[1,L+1); clipped at each panel end. Greedy panel trimming, never relabel ordinal phases.',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
