"""Integer orbit obstruction for two arbitrary commuting position shuffles."""
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import re
from allomorph_transcribing import QUOTE,ROOT

HERE=Path(__file__).resolve().parent


def contains(gens):
    det=lambda a,b:a[0]*b[1]-a[1]*b[0]
    index=0
    for i,g in enumerate(gens):
        for h in gens[:i]:
            index=math.gcd(index,det(g,h))
            if index==1:return lambda v:True
    if index:return lambda v:all(det(g,v)%index==0 for g in gens)
    if not gens:return lambda v:v==(0,0)
    x,y=gens[0];k=math.gcd(x,y);step=(x//k,y//k)

    # Take the gcd of integer coefficients in the primitive direction.
    axis=int(not step[0])
    div=math.gcd(*(g[axis]//step[axis] for g in gens))
    return lambda v:det(v,step)==0 and (v[axis]//step[axis])%div==0


def possible(txt,ct):
    graph={}
    v=n=0
    for ch,c in zip(txt,ct):
        # Head coordinates and root-card coordinates may coincide across kinds.
        graph.setdefault(ch,[]).append((c,-v,-n))
        graph.setdefault(c,[]).append((ch,v,n))
        if ch.lower() in 'aeiou':v+=1
        else:n+=1
    seen={}
    for root in graph:
        if root in seen:continue
        seen[root]=(0,0);stack=[root];component=[];rels=set()
        while stack:
            a=stack.pop()
            component.append(a)
            x,y=seen[a]
            for b,dx,dy in graph[a]:
                u,w=x+dx,y+dy
                if b not in seen:
                    seen[b]=(u,w);stack.append(b)
                elif seen[b]!=(u,w):
                    rels.add((u-seen[b][0],w-seen[b][1]))
        inside=contains(list(rels))
        for a,b in itertools.combinations(component,2):
            if type(a)==type(b) and inside((seen[a][0]-seen[b][0],seen[a][1]-seen[b][1])):return False
    return True


def same_state_pairs(txt):
    stack=[]
    seen={}
    requirements=[]
    for i,c in enumerate(txt):
        group=c.lower() in 'aeiou'
        state=tuple(stack)
        requirements.extend((j,i,txt[j]==c) for j in seen.get(state,[]))
        seen.setdefault(state,[]).append(i)
        if stack and stack[-1]==group:stack.pop()
        else:stack.append(group)
    return requirements


def main():
    source=ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    profiles={'letters':re.sub('[^a-z]','',QUOTE.lower()),'literal':QUOTE.replace('\n',' ')}
    rng=random.Random(1497);checks=[]
    for txt in profiles.values():
        for k in range(7):
            part=txt[k:k+96];root=rng.sample(range(83),83)
            heads=dict(zip(sorted(set(part)),rng.sample(range(48),len(set(part)))))
            u=v=0;ct=[]
            for ch in part:
                x,y=divmod(heads[ch],8)
                ct.append(root[((x-u)%6)*8+(y-v)%8])
                if ch.lower() in 'aeiou':u+=1
                else:v+=1
            assert possible(part,ct)
            checks.append(hashlib.sha256(json.dumps([root,heads],sort_keys=True).encode()).hexdigest())
    involutionKeys=[]
    for txt in profiles.values():
        deck=rng.sample(range(83),83)
        rows_= []
        for g in range(2):
            order=rng.sample(range(83),83);p=list(range(83))
            for a,b in zip(order[::2],order[1::2]):p[a],p[b]=b,a
            rows_.append(p)
        heads=dict(zip(sorted(set(txt)),rng.sample(range(83),len(set(txt)))))
        involutionKeys.append(hashlib.sha256(json.dumps([deck,rows_,heads],sort_keys=True).encode()).hexdigest())
        ct=[]
        for ch in txt:
            ct.append(deck[heads[ch]])
            deck=[deck[i] for i in rows_[int(ch.lower() in 'aeiou')]]
        assert all((ct[a]==ct[b])==same for a,b,same in same_state_pairs(txt))
    results=[]
    for prof,txt in profiles.items():
        req=[same_state_pairs(txt[i:i+96]) for i in range(len(txt)-95)]
        for name,row in rows.items():
            for kind,ct in [('target',row),('rotate',row[len(row)//2:]+row[:len(row)//2])]:
                hits=[(i,j) for i in range(len(txt)-95) for j in range(len(ct)-95)
                      if possible(txt[i:i+96],ct[j:j+96])]
                involutive=[(i,j) for i,rs in enumerate(req) for j in range(len(ct)-95)
                            if all((ct[j+a]==ct[j+b])==same for a,b,same in rs)]
                results.append(dict(profile=prof,panel=name,kind=kind,hits=hits,involutionPass=involutive))
    print([(a['profile'],a['panel'],a['kind'],len(a['hits'])) for a in results if a['hits']])
    files=(source,Path(__file__),HERE/'naugam_transcribing_scan.py',HERE/'allomorph_transcribing.json')
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,controlKeys=checks,involutionKeys=involutionKeys,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
