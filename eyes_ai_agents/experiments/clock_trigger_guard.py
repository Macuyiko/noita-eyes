"""Single marked read, fixed per-panel phase/readout, common multi-cycle label clock."""
from hashlib import sha256
import json
from pathlib import Path
import random
from clock_one_break import spectrum
from clock_return_cover import eye_masks,cover

HERE=Path(__file__).resolve().parent


def screen(panel,marked,jump,fixed):
    # The read head for eye c at time i is g**(-phase[i])(c).
    # If two eyes coincide, origin equality is exactly phase equality mod L.
    phases=[]
    elapsed=0
    for i,c in enumerate(panel):
        phases.append(elapsed)
        elapsed+=jump if i in marked else 1
    by={}
    for i,c in enumerate(panel):
        by.setdefault(c,[]).append((phases[i],i in marked))
    # All trigger reads use the same head: for their labels the true orbit has
    # one injective mapping from phase residue to label, also valid backwards.
    triggers=[(panel[i],phases[i]) for i in sorted(marked)]
    result={}
    for k,initial in fixed.items():
        mask=initial
        for c,observations in by.items():
            residues={v%k for v,flag in observations}
            ordinary={v%k for v,flag in observations if not flag}
            special={v%k for v,flag in observations if flag}
            if (ordinary & special or len(special)>1 or
                any((v+1)%k in residues for v in ordinary) or
                any((v+jump)%k in residues for v in special)):
                mask &= ~(1<<c)
        tr_labels={c for c,v in triggers}
        if (len({v%k for c,v in triggers})!=len(tr_labels)
            or len({(c,v%k) for c,v in triggers})!=len(tr_labels)
            or any(not mask>>c&1 for c in tr_labels)):
            for c in tr_labels:mask &= ~(1<<c)
        if mask.bit_count()>=k:result[k]=mask
    return result


def main():
    source=HERE.parent/'data/corpus.json'
    obj=json.loads(source.read_bytes())
    data=obj['full']
    cases=[]
    omitted={}
    for name,p in data.items():
        fixed=eye_masks([v for n,v in data.items() if n!=name])
        omitted[name]=spectrum(fixed)
        if not omitted[name]:continue
        for i in range(1,len(p)):
            for jump in (-1,0,2,3):
                if jump==0:continue  # repeating the special input repeats the output
                m=screen(p[1:],{i-1},jump,fixed)
                if cover(m,83):
                    fit=spectrum(m)
                    if fit:cases.append([name,i,jump,fit])
    rng=random.Random(1854)
    fixtures=[]
    # One exceptional head with adjacent ordinary/special read slots: ordinary
    # +1 guard fails for the entire read set, but the input-specific guard holds.
    for jump in (-1,2,3):
        lengths=[37,46]
        deck=rng.sample(range(83),83)
        orbits=[deck[:37],deck[37:]]
        trigger=(0,0)
        # Ensure landing on the preceding readable slot would be allowed for
        # hypothetical ordinary motion of the trigger (except for reverse step).
        legal=[trigger,(0,36)]
        for q,cycle in enumerate(orbits):
            for h in range(2,len(cycle)-1,3):
                if q==0 and h in ((-jump)%len(cycle),1,35):continue
                legal.append((q,h))
        assert all((q,(h-(jump if (q,h)==trigger else 1))%len(orbits[q])) not in legal for q,h in legal)
        sample={}
        marks={}
        for name,p in data.items():
            clock=rng.randrange(83)
            row=[]
            used=set()
            for t in range(len(p)-1):
                q,h=trigger if name=='E3' and t%11==4 else rng.choice(legal[1:])
                if (q,h)==trigger:used.add(t)
                row.append(orbits[q][(h+clock)%len(orbits[q])])
                clock+=jump if (q,h)==trigger else 1
            sample[name]=[None,*row]
            marks[name]=used
        fixed=eye_masks([row for n,row in sample.items() if n!='E3'])
        m=screen(sample['E3'][1:],marks['E3'],jump,fixed)
        assert all(k in m and all(m[k]>>c&1 for c in orb) for k,orb in zip(lengths,orbits))
        fixtures.append(dict(jump=jump,triggers=len(marks['E3']),key_sha256=sha256(bytes(deck)).hexdigest()))
    return dict(cases=cases,omitted=omitted,checked=4*sum(len(p)-1 for p in data.values()),
                seed=1854,fixtures=fixtures,coords='raw0, listed index is emitting trigger cell',
                hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in
                        (source,Path(__file__),HERE/'clock_one_break.py',HERE/'clock_return_cover.py')})


if __name__=='__main__':
    print(json.dumps(main(),separators=(',',':')))
