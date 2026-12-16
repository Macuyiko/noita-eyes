"""Exact initial-inventory screen for two readable trigger heads per auxiliary bank."""
import hashlib
import itertools
import json
from collections import Counter,defaultdict
from pathlib import Path
from class_return_capacity import ROOT,build


def bit(x):
    return 1<<x


def bank_profiles(data,k=2):
    full=(1<<83)-1
    heads={row[0] for row in data.values()}
    out=[]
    for triggers in itertools.combinations(range(83),k):
        ts=sum(map(bit,triggers))
        possible=full
        for z in heads-set(triggers):
            possible&=~bit(z)
        for s in data.values():
            for i,z in enumerate(s):
                if z in triggers:
                    if i+1<len(s):
                        possible&=~bit(s[i+1])
                    break
                possible&=~bit(z)
        if possible&ts==ts and possible.bit_count()>=20:
            out.append((triggers,ts,possible))
    return out


def profiles_pairs(data):
    banks=bank_profiles(data)
    for a,b in itertools.combinations(banks,2):
        at,am,av=a
        bt,bm,bv=b
        if am&bm:
            continue
        av&=~bm
        bv&=~am
        if av.bit_count()>=20 and bv.bit_count()>=20 and (av|bv).bit_count()>=40:
            yield at,bt,av,bv


def main():
    cp=ROOT/'data/corpus.json'
    data=json.loads(cp.read_text())['full']
    assert sum(map(len,data.values()))==1036
    heads={row[0] for row in data.values()}
    banks=bank_profiles(data)
    hist=Counter()
    patterns=defaultdict(int)
    for a,b,av,bv in profiles_pairs(data):
        ah=tuple(sorted(heads.intersection(a)))
        bh=tuple(sorted(heads.intersection(b)))
        hist[len(ah)+len(bh)]+=1
        patterns[str(sorted([ah,bh]))]+=1
    groups={x:[y for y in range(83) if any(set(t)=={x,y} for t,_,_ in banks)] for x in sorted(heads)}
    print(len(banks),hist,groups)
    me=Path(__file__).resolve()
    result=dict(banks=len(banks),header_partner_labels=groups,pair_histogram=hist,header_patterns=patterns,
                coords='all nine raw[0:end), common reset; first-use prefix and first following read; retrospective',
                hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [cp,me]})
    me.with_suffix('.json').write_text(json.dumps(result))


if __name__=='__main__':
    main()
