"""Which guarded offsets can still attain eight different five-cell openings?"""
import hashlib
import itertools
import json
from pathlib import Path
from naugam_unread_predecessors import ROOT,N,records
FULL=(1<<N)-1


def rotate(mask,d):
    d%=N
    return ((mask<<d)|(mask>>(N-d)))&FULL


def grid(rows):
    groups=[('E1','W1','E2'),('W2','W3','E3','W4','E4','E5')]
    labels=[[rows[n][0] for n in group] for group in groups]
    partners=[(48,62,13),(5,49,75,54)]
    pairs=[(a,b) for aa,bb in zip(labels,partners) for a in aa for b in bb]
    obs=list(records(rows))
    by={c:[(t,f) for _,t,x,f in obs if x==c] for c in set(sum(labels,[]))|set(sum(map(list,partners),[]))}
    profiles={(a,b):[(t,t if a in f else sum(v//2 for v in f.values())) for t,f in by[b]] for a,b in pairs}
    def assign(left,right,allowed,required):
        def match(i,used):
            if len(used)==required:return True
            if len(right)-i<required-len(used):return False
            return match(i+1,used) or any(match(i+1,used|{a}) for a in left if a not in used and allowed[a,right[i]])
        return match(0,set())
    out={}
    for D in range(1,N):
        for S in range(N):
            r=(D+S)%N;K=min(r,N-r)
            if K<9:continue
            H=(1<<K)-1
            mask=[H]
            while len(mask)<N and mask[-1]!=FULL:mask.append(mask[-1]|rotate(mask[-1],D))
            def possible(t,bound):
                return rotate(mask[min(bound,len(mask)-1)],-t*S)
            eligible={}
            for c,rr in by.items():
                m=FULL
                for t,_ in rr:m&=possible(t,t)
                eligible[c]=m
            if any(not eligible[c] for c in eligible):
                out[f'{D}/{S}']='unary';continue
            allowed={}
            for a,b in pairs:
                m=eligible[a]&rotate(eligible[b],-D)
                for t,cap in profiles[a,b]:m&=rotate(possible(t,cap),-D)
                allowed[a,b]=bool(m)
            basic={(a,b):bool(eligible[a]&rotate(eligible[b],-D)) for a,b in pairs}
            def both(edges):return all(assign(aa,bb,edges,k) for aa,bb,k in zip(labels,partners,(2,4)))
            out[f'{D}/{S}']='survives' if both(allowed) else 'shield' if both(basic) else 'adjacency'
    return out


if __name__=='__main__':
    from collections import Counter
    source=ROOT/'data/corpus.json';rows=json.loads(source.read_bytes())['full']
    result=grid(rows);print(Counter(result.values()),result['2/39'],flush=True)
    prior=Path(__file__).with_name('naugam_normalized_prefixes.json')
    w=json.loads(prior.read_bytes())['joint']['separated']['witness']
    import random
    rng=random.Random(37);control={}
    for n,r in rows.items():
        deck=w['root'].copy();line=[]
        for h in w['heads'][n]+[rng.randrange(w['K']) for _ in r[7:]]:
            line.append(deck[h]);j=(h+w['D'])%N;deck[h],deck[j]=deck[j],deck[h]
            S=w['S'];deck=deck[-S:]+deck[:-S]
        assert line[:7]==r[:7]
        control[n]=line
    comparison=grid(control);assert comparison['2/39']=='survives'
    print(Counter(comparison.values()),flush=True)
    certificates={}
    for a,b in [(27,49),(50,48)]:
        evidence=[]
        for name,t,c,f in records(rows):
            if c!=b:continue
            cap=t if a in f else sum(v//2 for v in f.values())
            permitted=[j for j in range(41) if any((j+2+39*t-2*k)%83<41 for k in range(cap+1))]
            evidence.append(dict(panel=name,raw=t,passive_cap=cap,permitted_header_slots=permitted))
        certificates[str((a,b))]=next([i,j] for i,j in itertools.combinations(evidence,2) if not set(i['permitted_header_slots'])&set(j['permitted_header_slots']))
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(certificates=certificates,results=result,control=comparison,control_sha256=hashlib.sha256(json.dumps(control,sort_keys=True).encode()).hexdigest(),coordinates='raw0 header-inclusive; widest contiguous guarded read window per D,S',sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,path,Path(__file__).with_name('naugam_unread_predecessors.py'))})))
