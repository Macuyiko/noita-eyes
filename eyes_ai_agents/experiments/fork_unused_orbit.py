"""Count branch-read patterns under the exact unused-label / unused-head symmetry."""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
from crib_seed_unknown_classes import rows_for
from fork_nine_headers import replay


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json';rows=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    prior=here/'fork_dynamic_headers.json';key=json.loads(prior.read_bytes())['opening'][0]
    recipe=here/'fork_constant_physical.json';seed=json.loads(recipe.read_bytes())['seed']
    base=np.array(rows_for(seed)[0]);delta=np.arange(83);delta[:16]=(np.arange(16)+1)%16
    moves=[base,delta[base]];inv=[np.argsort(r) for r in moves]
    spans={'E1':50,'W1':50,'E4':43,'E5':43}
    root=key['root'];tags=key['tags'];used={};cards=set();branches=[];branch_names=[]
    for name,row in rows.items():
        state=np.arange(83);end=spans.get(name,key['stops'][name])
        for t,c in enumerate(row[:end]):
            h=int(np.flatnonzero(state==root.index(c))[0]);cls=tags[h]
            assert cls>0
            used[h]=cls;cards.add(c);state=state[moves[cls-1]]
        if name not in spans:
            branches.append((row[end],np.argsort(state)));branch_names.append(name)
    unseen=sorted(set(range(83))-cards);free=sorted(root.index(c) for c in unseen)
    novel=sorted({c for c,_ in branches if c in unseen})
    placements=list(itertools.permutations(free,len(novel)))
    # Each placement represents the same (len(free)-len(novel))! completions.
    reads=np.array([[back[loc[novel.index(c)] if c in novel else root.index(c)] for c,back in branches] for loc in placements])
    occupied=set(used);blocked={int(inv[k-1][h]) for h,k in used.items()}
    choices={}
    for h in set(range(83))-occupied-blocked:
        valid=[k for k in (1,2) if inv[k-1][h] not in occupied|{h}]
        if valid:choices[h]=valid
    bins=Counter();examples={};layouts=0;sets=0
    for extra in itertools.combinations(sorted(choices),37-len(used)):
        chosen=set(extra)
        allowed=[[k for k in choices[h] if inv[k-1][h] not in chosen] for h in extra]
        weight=int(np.prod([len(x) for x in allowed]))
        if not weight:continue
        sets+=1;layouts+=weight
        enabled=np.zeros(83,dtype=int);enabled[list(occupied|chosen)]=1
        masks=enabled[reads]@(1<<np.arange(len(branches)))
        for mask,n in zip(*np.unique(masks,return_counts=True)):
            mask=int(mask);bins[mask]+=weight*int(n)
            if mask in examples:continue
            placement=placements[int(np.flatnonzero(masks==mask)[0])]
            new=root.copy();assignment=dict(zip(placement,novel))
            assignment.update(zip(sorted(set(free)-assignment.keys()),sorted(set(unseen)-set(novel))))
            for h,c in assignment.items():new[h]=c
            label=[used.get(h,0) for h in range(83)]
            for h,opt in zip(extra,allowed):label[h]=opt[0]
            assert sum(k>0 for k in label)==37 and all(not k or label[inv[k-1][h]]==0 for h,k in enumerate(label))
            decoded=replay(new,label,moves,rows)
            assert all(len(decoded[a])>=end for a,end in spans.items())
            observed=sum((len(decoded[a])>key['stops'][a])<<i for i,a in enumerate(branch_names))
            assert observed==mask
            examples[mask]=dict(root=new,tags=label,stops={a:len(x) for a,x in decoded.items()})
    assert sum(bins.values())==layouts*len(placements)
    print(branch_names,len(used),len(unseen),novel,sets,layouts,len(placements),dict(sorted(bins.items())))
    files=[Path(__file__),corpus,prior,recipe,here/'crib_seed_unknown_classes.py',here/'fork_nine_headers.py']
    here.joinpath('fork_unused_orbit.json').write_text(json.dumps(dict(names=branch_names,used_heads=used,unseen=unseen,novel=novel,placements=len(placements),
        layouts=layouts,head_sets=sets,counts=bins,witnesses=examples,coordinates='N1638 strong fit; raw first previously divergent CT per auxiliary panel',
        hashes={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in files})))
if __name__=='__main__':main()
