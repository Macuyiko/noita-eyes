"""Common-origin matching for fixed Naugam readable head sets, arbitrary inputs."""
from pathlib import Path
from hashlib import sha256
import json
import random
from naugam_full_domains import ALL,rot

def pre(mask,hit,heads,d,s):
    r=rot(mask,-s)
    if hit:return heads & rot(r,-d)
    # >=3 possible heads, so some swap misses any given stationary card.
    return r | (rot(heads&r,d))
    
def domains(rows,heads,d,s):
    out=[]
    for row in rows:
        masks=[ALL]*83
        for c in reversed(row):
            masks=[pre(v,j==c,heads,d,s) if v!=ALL or j==c else ALL for j,v in enumerate(masks)]
        out.append(masks)
    return out

def matching(rows):
    a=rows[0].copy()
    for r in rows[1:]:
        for i,v in enumerate(r):a[i]&=v
    owners={}
    def augment(i,seen):
        bits=a[i]
        while bits:
            b=bits&-bits;bits-=b
            if b in seen:continue
            seen.add(b)
            if b not in owners or augment(owners[b],seen):
                owners[b]=i
                return True
        return False
    for i in sorted(range(83),key=lambda j:a[j].bit_count()):
        if not augment(i,set()):return False,i,a[i].bit_count()
    return True,None,None

def test(rows,heads,d,s):
    return matching(domains(rows,heads,d,s))

def main():
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'naugam_chart_gap_check.json',here/'naugam_full_domains.py',Path(__file__)]
    panels=json.loads(files[0].read_bytes())['full']
    results=[]
    for spec in json.loads(files[1].read_bytes())['results']:
        d,s,symbols=spec['d'],spec['s'],spec['heads']
        heads=sum(1<<int(i) for i in symbols)
        rng=random.Random(2022)
        deck=rng.sample(range(83),83)
        plant=[]
        for row in panels.values():
            a=deck.copy();w=[]
            for _ in row:
                h=rng.choice(symbols);w.append(a[h]);j=(h+d)%83
                a[h],a[j]=a[j],a[h];a=a[-s:]+a[:-s]
            plant.append(w)
        masks=domains(plant,heads,d,s)
        assert all(m[card]>>p&1 for m in masks for p,card in enumerate(deck)) and matching(masks)[0]
        for start in (0,1):
            rows=[w[start:] for w in panels.values()]
            status=test(rows,heads,d,s)
            r=dict(d=d,s=s,chart=spec['chart'],start=start,status=status)
            if not status[0]:
                lo,hi=0,max(map(len,rows))
                while hi-lo>1:
                    n=(hi+lo)//2
                    if test([w[:n] for w in rows],heads,d,s)[0]:lo=n
                    else:hi=n
                prefixes=[w[:hi] for w in rows]
                masks=domains(prefixes,heads,d,s)
                active=list(range(9))
                for i in range(9):
                    trial=[j for j in active if j!=i]
                    if trial and not matching([masks[j] for j in trial])[0]:active=trial
                sub=[masks[j] for j in active]
                _,card,size=matching(sub)
                r.update(prefix=hi,panels=[list(panels)[j] for j in active],card=card,common_slots=size,
                         individual_slots=[[p for p in range(83) if m[card]>>p&1] for m in sub])
            results.append(r)
            print(d,s,spec['chart'],start,r.get('prefix'),r.get('panels'),r.get('card'),r.get('common_slots'),flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,coords='Nine raw[start:end) panels, same arbitrary initial permutation, free inputs from stated head set; prefix length counts from start. Entire target previously exposed.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))

if __name__=='__main__':main()
