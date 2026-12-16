"""Read a continuation with no source lookup or future plaintext supplied to the decoder."""
import hashlib
import itertools
import json
import random
import re
from pathlib import Path
from hermetic_naugam_returns import screen, values
from naugam_blind_crib_capacity import physical, ROOT
from naugam_full_domains import propagate

HERE=Path(__file__).resolve().parent


def charts(text,ct,rate,cap=160):
    letters=sorted(set(text))
    found=[]
    nodes=0
    def visit(dom):
        nonlocal nodes
        if nodes>=cap:return False
        nodes+=1
        dom=screen(text,ct,rate,dom)
        if not dom:return True
        pairs=[(mask.bit_count(),a,b,mask) for (a,b),mask in dom.items() if a<b and mask.bit_count()>1]
        if pairs:
            _,a,b,mask=min(pairs)
            for x in values(mask):
                child=dom.copy()
                child[a,b]=1<<x
                child[b,a]=1<<((-x)%83)
                if not visit(child):return False
            return True
        chart={a:next(values(dom[text[0],a])) for a in letters}
        origins=list(range(83));labels={}
        for a,c in zip(text,ct):
            h=chart[a];o=origins[h]
            if o in labels:
                if labels[o]!=c:return True
            elif c in labels.values():return True
            else:labels[o]=c
            j=(h+1)%83
            origins[h],origins[j]=origins[j],origins[h]
            origins=origins[-rate:]+origins[:-rate]
        found.append((chart,{labels[o]:i for i,o in enumerate(origins) if o in labels}))
        return True
    complete=visit(None)
    return found,complete,nodes


def decode(text,prefix,ct,rate):
    fits,done,nodes=charts(text,prefix,rate)
    report=dict(chartsFound=len(fits),complete=done,nodes=nodes)
    if not done:return report
    assert fits
    support=[set() for _ in ct]
    examples=[set() for _ in ct]
    rng=random.Random(1495)
    for chart,initial in fits:
        byslot={h:a for a,h in chart.items()}
        ds,_=propagate({'p':ct},83,1,rate,initial=initial)
        assert ds
        residues=set(range(83))-set(initial.values())
        missing=sorted(set(range(83))-set(initial))
        for t,c in enumerate(ct):
            support[t].update(byslot.get(h,-1) for h in values(ds['p'][t][c]))
        for _ in range(64):
            free=rng.sample(sorted(residues),len(missing))
            pos=initial|dict(zip(missing,free))
            for t,c in enumerate(ct):
                h=pos[c]
                token=byslot.get(h,-1)
                examples[t].add(token)
                j=(h+1)%83
                pos={x:((j if p==h else h if p==j else p)+rate)%83 for x,p in pos.items()}
    for empirical,outer in zip(examples,support):assert empirical<=outer
    forced={t:next(iter(v)) for t,v in enumerate(support) if len(v)==1 and -1 not in v}
    report.update(forced=forced,ambiguous=[t for t,v in enumerate(examples) if len(v)>1],
                  unseen=[t for t,v in enumerate(support) if v=={-1}],support=[sorted(v) for v in support])
    return report


def main():
    source=ROOT/'experiments/kalevala_source/resources/text.bin'
    baseline=HERE/'naugam_blind_crib_capacity.json'
    prose=re.sub('[^a-z]','',source.read_bytes().decode('utf-8-sig').lower())
    offsets=json.loads(baseline.read_bytes())['offsets']
    results=[]
    for seed,settings in [(1494002,[(8,19,21),(56,32,8),(117,13,31)]),(1495,[(11,33,8),(73,26,13),(99,19,21)])]:
        rng=random.Random(seed)
        for i,d,s in settings:
            off=offsets[i]
            text=[ord(c)-97 for c in prose[off:off+120]]
            ct,key=physical(text,d,s,rng)
            report=decode(text[:96],ct[:96],ct[96:],s*pow(d,-1,83)%83)
            for t,c in report.get('forced',{}).items():assert c==text[96+t]
            for t in report.get('unseen',[]):assert text[96+t] not in text[:96]
            print(i,report['complete'],report['chartsFound'],report['nodes'],report.get('forced'),len(report.get('ambiguous',[])),flush=True)
            results.append(dict(index=i,keyHash=hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest(),**report))
    files=(source,baseline,Path(__file__),HERE/'hermetic_naugam_returns.py',HERE/'naugam_full_domains.py',HERE/'naugam_blind_crib_capacity.py')
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
