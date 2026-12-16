"""Freeze every feasible normalized chart within a 100k enumeration cap and forecast."""
import hashlib
import itertools
import json
import math
import random
import re
from pathlib import Path
from naugam_blind_crib_capacity import ROOT,physical
from hermetic_naugam_returns import screen,values

HERE=Path(__file__).resolve().parent


def forecast(text,ct,future,rate):
    domains=screen(text,ct,rate)
    letters=sorted(set(text));ref=text[0]
    options=[list(values(domains[ref,a])) for a in letters]
    size=math.prod(map(len,options))
    if size>100000:return dict(size=size,status='cap')
    steps=next((i for i,c in enumerate(future) if c not in letters),len(future))
    forecasts=[set() for _ in range(steps)]
    charts=0
    for heads in itertools.product(*options):
        if len(set(heads))!=len(heads):continue
        mapping=dict(zip(letters,heads))
        deck=list(range(83));labels={};used=set()
        for i,c in enumerate(text+future[:steps]):
            h=mapping[c];origin=deck[h]
            if i<len(ct):
                if origin in labels:
                    if labels[origin]!=ct[i]:break
                elif ct[i] in used:break
                else:
                    labels[origin]=ct[i]
                    used.add(ct[i])
            else:forecasts[i-len(ct)].add(labels.get(origin,-1))
            j=(h+1)%83
            deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-rate:]+deck[:-rate]
        else:charts+=1
    assert charts
    predictions={i:next(iter(v)) for i,v in enumerate(forecasts) if len(v)==1 and -1 not in v}
    return dict(size=size,status='enumerated',charts=charts,steps=steps,predictions=predictions)


def main():
    source=ROOT/'experiments/kalevala_source/resources/text.bin'
    baseline=HERE/'naugam_blind_crib_capacity.json'
    prose=re.sub('[^a-z]','',source.read_bytes().decode('utf-8-sig').lower())
    offsets=json.loads(baseline.read_bytes())['offsets']
    results=[]
    rng=random.Random(1494002)
    for i,d,s in [(8,19,21),(56,32,8),(117,13,31)]:
        off=offsets[i]
        text=[ord(c)-97 for c in prose[off:off+120]]
        ciphertext,_=physical(text,d,s,rng)
        result=forecast(text[:96],ciphertext[:96],text[96:],s*pow(d,-1,83)%83)
        for t,c in result.get('predictions',{}).items():assert c==ciphertext[96+t]
        print(i,result,flush=True)
        results.append(result)
    files=(Path(__file__),source,baseline,HERE/'naugam_blind_crib_closure.json')
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
