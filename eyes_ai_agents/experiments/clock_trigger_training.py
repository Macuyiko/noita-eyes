"""Known trigger schedule calibration for an unknown 83-cycle chart and guarded read set."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent
ALL=(1<<83)-1


def rot(x,n):
    n%=83
    return ((x<<n)&ALL)|(x>>(83-n))


def bits(mask):
    while mask:
        value=mask&-mask
        yield value.bit_length()-1
        mask-=value


def guard(normal):
    # Origin zero is the exceptional head; its advance is +2.
    return not (normal&1 or normal&(1<<81) or rot(normal|1,1)&normal)


def generate(lengths,k,seed):
    rng=random.Random(seed)
    deck=rng.sample(range(83),83)
    base=sorted(rng.sample(range(2,81-(k-3)),k-2))
    heads=[82]+[v+i for i,v in enumerate(base)]
    assert len(set(heads))==k-1 and guard(sum(1<<v for v in heads))
    rows=[]; texts=[]
    for n in lengths:
        t=rng.randrange(1,11)
        m=set()
        while t<n:
            m.add(t)
            t+=rng.randint(2,12)
        phase=0; row=[]; word=[]
        for t in range(n):
            h=0 if t in m else rng.choice(heads)
            row.append(deck[(h+phase)%83])
            word.append(h)
            phase+=1+(h==0)
        rows.append(row);texts.append(word)
    return rows,texts,deck


def train(rows,marks):
    domains=[ALL]*83
    times=[set() for _ in domains]
    for row,flags in zip(rows,marks,strict=True):
        phase=0
        for c,b in zip(row,flags,strict=True):
            if b:domains[c]&=1<<(phase%83)
            else:times[c].add(phase%83)
            phase+=1+b
    feasible=[]
    for c,ts in enumerate(times):
        neg=sum(1<<(-t%83) for t in ts)
        feasible.append({p:rot(neg,p) for p in bits(domains[c]) if guard(rot(neg,p))})
    pinned=0
    while True:
        singles=0
        changed=False
        for c,choices in enumerate(feasible):
            dom=sum(1<<p for p in choices)
            if not dom:return
            if dom&(dom-1)==0:
                if singles&dom:return
                singles|=dom
            domains[c]=dom
        for c,choices in enumerate(feasible):
            keep=ALL
            for p,h in list(choices.items()):
                if (len(choices)>0 and domains[c].bit_count()>1 and (1<<p)&singles) or not guard(pinned|h):
                    del choices[p]
                    changed=True
                else:keep &= h
            if not choices:return
            if keep&~pinned:
                pinned|=keep
                changed=True
        if not changed:return domains,pinned


def decode(ct,domains,pinned):
    # Retain all reachable phases. Successor phases depend only on whether h is zero.
    allowed=1
    for h in range(1,83):
        if guard(pinned|(1<<h)):allowed|=1<<h
    layers=[]
    phases={0}
    for c in ct:
        row={}
        following=set()
        for phase in phases:
            heads=rot(domains[c],-phase)&allowed
            if heads:
                row[phase]=heads
                if heads&1:following.add((phase+2)%83)
                if heads&~1:following.add((phase+1)%83)
        phases=following
        layers.append(row)
    if not phases:return
    output=[]
    for row in reversed(layers):
        prev=set();union=0
        for phase,heads in row.items():
            kept=(heads&1 if (phase+2)%83 in phases else 0)|(heads&~1 if (phase+1)%83 in phases else 0)
            if kept:
                prev.add(phase);union|=kept
        phases=prev;output.append(union)
    return output[::-1]


def main():
    source=HERE.parent/'data/corpus.json'
    obj=json.loads(source.read_bytes())
    lengths=[len(row)-1 for row in obj['full'].values()]
    results=[]
    for k in (24,37):
        for seed in range(24):
            rows,txt,deck=generate(lengths,k,185800+seed+100*k)
            samples=[]
            for budget in (32,64,200):
                train_ct=[r[:budget] for r in rows[:8]]
                labels=[[h==0 for h in w[:budget]] for w in txt[:8]]
                fit=train(train_ct,labels)
                assert fit
                dom,required=fit
                assert all(dom[c]>>p&1 for p,c in enumerate(deck))
                masks=decode(rows[8],dom,required)
                assert masks and all(v>>h&1 for v,h in zip(masks,txt[8],strict=True))
                wrong=list(rows[8])
                rng=random.Random(9200+seed)
                mapping=rng.sample(range(83),83)
                wrong=[mapping[c] for c in wrong]
                samples.append(dict(budget=budget,fixed_slots=sum(v.bit_count()==1 for v in dom),
                    forced_normal_heads=required.bit_count(),exact=sum(v.bit_count()==1 for v in masks),
                    trigger=sum(v==1 for v in masks),ordinary=sum(v&1==0 for v in masks),
                    true_triggers=txt[8].count(0),rejected_control=decode(wrong,dom,required) is None))
            results.append(dict(k=k,seed=seed,key_sha256=hashlib.sha256(bytes(deck)).hexdigest(),samples=samples))
    summary=[]
    for k in (24,37):
        for budget in (32,64,200):
            batch=[s for r in results if r['k']==k for s in r['samples'] if s['budget']==budget]
            summary.append(dict(k=k,budget=budget,**{field:sum(s[field] for s in batch)
                for field in ('fixed_slots','exact','trigger','ordinary','true_triggers','rejected_control')},
                full_decode=sum(s['exact']==lengths[8] for s in batch)))
    return dict(results=results,summary=summary,lengths=lengths,seed_rule='185800 + seed + 100*k',
                coords='synthetic bodies, header omitted',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in (source,Path(__file__))})


if __name__=='__main__':print(json.dumps(main(),separators=(',',':')))
