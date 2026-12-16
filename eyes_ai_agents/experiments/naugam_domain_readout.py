"""Read forced slots using relative letter domains without enumerating complete charts."""
from pathlib import Path
import hashlib
import json
import random
import re
from hermetic_naugam_returns import screen, values
from naugam_blind_crib_capacity import physical, filter_rates, intervals, ROOT
import numpy as np
from naugam_full_domains import ALL,step

HERE=Path(__file__).resolve().parent


def infer(pt,ct,r):
    n=len(pt)
    domains=screen(pt,ct[:n],r)
    letters=sorted(set(pt))
    ref=min(letters,key=lambda a:(-sum(domains[a,b].bit_count()==1 for b in letters),sum(domains[a,b].bit_count() for b in letters),a))
    heads={a:domains[ref,a] for a in letters}
    states=[[ALL]*83 for _ in range(len(ct)+1)]
    for _ in range(24):
        before=sum(x.bit_count() for state in states for x in state)
        for t,a in enumerate(pt):heads[a]&=states[t][ct[t]]
        used=sum(1<<p for p in {v.bit_length()-1 for v in heads.values() if v.bit_count()==1})
        for a,v in heads.items():
            if v.bit_count()>1:heads[a]&=~used
            assert heads[a]
        for t,a in enumerate(pt):states[t][ct[t]]&=heads[a]
        for ids in (range(len(ct)),reversed(range(len(ct)))):
            for t in ids:assert step(states[t],states[t+1],ct[t],1,r)
        for state in states:
            pins=[v for v in state if v.bit_count()==1]
            assert len(pins)==len(set(pins))
            for j,v in enumerate(state):
                if v.bit_count()>1:state[j]&=~sum(pins)
                assert state[j]
        if before==sum(x.bit_count() for state in states for x in state):break
    byslot={v.bit_length()-1:a for a,v in heads.items() if v.bit_count()==1}
    forced={}
    for t in range(n,len(ct)):
        bits=states[t][ct[t]]
        if bits.bit_count()==1 and bits.bit_length()-1 in byslot:
            forced[t-n]=byslot[bits.bit_length()-1]
    return dict(forced=forced,anchored=len(byslot),ref=ref)


def main():
    source=ROOT/'experiments/kalevala_source/resources/text.bin'
    baseline=HERE/'naugam_blind_crib_capacity.json'
    prose=re.sub('[^a-z]','',source.read_bytes().decode('utf-8-sig').lower())
    offsets=json.loads(baseline.read_bytes())['offsets']
    results=[]
    for seed,ss in [(1494002,[(8,19,21),(56,32,8),(117,13,31)]),(1495,[(11,33,8),(73,26,13),(99,19,21)])]:
        rng=random.Random(seed)
        for i,d,s in ss:
            off=offsets[i]
            text=[ord(c)-97 for c in prose[off:off+120]]
            ct,_=physical(text,d,s,rng)
            flags=filter_rates(np.array(text[:96]),intervals(ct[:96]))
            rates=[int(x)+1 for x in np.flatnonzero(flags[:,1]) if screen(text[:96],ct[:96],int(x)+1)]
            assert s*pow(d,-1,83)%83 in rates
            probes=[infer(text[:96],ct,rate) for rate in rates]
            forced={t:a for t,a in probes[0]['forced'].items() if all(p['forced'].get(t)==a for p in probes)}
            report=dict(forced=forced,rates=rates,anchored=[p['anchored'] for p in probes])
            for t,c in report['forced'].items():assert c==text[96+t]
            print(i,report)
            results.append(dict(index=i,**report))
    files=(source,baseline,Path(__file__),HERE/'naugam_full_domains.py',HERE/'hermetic_naugam_returns.py')
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
