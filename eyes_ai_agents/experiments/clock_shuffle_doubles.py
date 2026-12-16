"""Restrictions on double-producing plaintext bigrams for a one-shuffle clock."""
import hashlib
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent
N=83
FULL=(1<<N)-1
def rot(x,k):
    k%=N
    return ((x<<k)|(x>>(N-k)))&FULL

def chart_possible(ticksets,edges):
    endpoints=edges|rot(edges,-1)
    domains=[]
    for ticks in ticksets:
        reads=sum(1<<((-t)%N) for t in ticks)
        dom=[]
        for start in range(N):
            forced=endpoints|rot(reads,start)
            if not ((forced & rot(forced,1)) & ~edges):
                dom.append(start)
        if not dom:return False
        domains.append(dom)
    owner={}
    def match(c,used):
        for slot in domains[c]:
            if slot in used:continue
            used.add(slot)
            if slot not in owner or match(owner[slot],used):
                owner[slot]=c
                return True
        return False
    return all(match(c,set()) for c in sorted(range(N),key=lambda c:len(domains[c])))

def analyze(rows,budgets,check=False):
    sets=[{t for row in rows for t,c in enumerate(row) if c==x} for x in range(N)]
    # For a nontrivial orbit with only diagonal double exceptions there
    # can be no neighboring readable positions anywhere on that orbit.
    eligible=[]
    for length in range(2,N+1):
        possible=0
        for times in sets:
            slots={t%length for t in times}
            possible+=all((t+1)%length not in slots for t in slots)
        eligible.append(possible)
    masks=[]
    for c,times in enumerate(sets):
        ticks={t%N for t in times}
        collisions={t for t in ticks if (t+1)%N in ticks}
        if len(collisions)>=2:
            masks.append((c,sum(1<<((-t)%N) for t in collisions)))
    masks.sort(key=lambda p:(-p[1].bit_count(),p[0]))
    options=[sorted({rot(x,i) for i in range(N)}) for c,x in masks]
    def close(x):
        # If both outside edges of a three-edge path are required, so is
        # its middle edge. Filling such single gaps creates no new gap.
        return x | (rot(x,1)&rot(x,-1))
    profiles=[]
    for limit in budgets:
        visited=set(); nodes=0
        def search(mask):
            nonlocal nodes
            mask=close(mask)
            if mask.bit_count()>limit or mask in visited:return None
            visited.add(mask);nodes+=1
            if nodes>350000:raise TimeoutError
            # Every eye's collision offsets have to fit under some translation.
            branch=None
            for candidates in options:
                if any((v & mask)==v for v in candidates):continue
                choices={close(v|mask) for v in candidates}
                choices=[x for x in choices if x.bit_count()<=limit]
                if not choices:return None
                if branch is None or len(choices)<len(branch):branch=choices
            if branch is None:
                if not check or chart_possible([{t%N for t in ts} for ts in sets],mask):
                    return mask
                if mask.bit_count()==limit:return None
                branch=[close(mask|(1<<i)) for i in range(N) if not mask&(1<<i)]
            for x in sorted(branch,key=lambda v:(v.bit_count(),v)):
                witness=search(x)
                if witness is not None:return witness
            return None
        try:
            w=search(masks[0][1] if masks else 0)
            status='exhausted' if w is None else 'projection fits'
        except TimeoutError:
            status='unknown';w=None
        profiles.append(dict(limit=limit,status=status,nodes=nodes,edges=w))
        if w is not None or status=='unknown':break
    return dict(eligible=eligible,profiles=profiles,masks=masks)

def main():
    source=HERE.parent/'data/corpus.json';r=json.loads(source.read_bytes())['full']
    rows=[row[1:] for row in r.values()]
    rng=random.Random(1887);deck=rng.sample(range(N),N)
    heads=[0,1,2,4,5]+list(range(8,72,2))
    plant=[[deck[(rng.choice(heads)+t)%N] for t in range(len(row))] for row in rows]
    edges=sum((h+1)%N in heads for h in heads)
    ticks=[{t%N for row in plant for t,c in enumerate(row) if c==x} for x in range(N)]
    actual_edges=sum(1<<h for h in heads if (h-1)%N in heads)
    assert chart_possible(ticks,actual_edges)
    gate=analyze(plant,[edges])
    assert gate['profiles'][0]['status']=='projection fits'
    control=[]
    for row in rows:
        key=rng.sample(range(N),N);control.append([key[c] for c in row])
    return dict(matching_target=analyze(rows,[9],True),matching_control=analyze(control,[9],True),target=analyze(rows,range(4,12)),control=analyze(control,range(4,12)),gate=gate,plantkey=hashlib.sha256(bytes(deck+heads)).hexdigest(),
        frame='common reset at raw1; diagonal-only proof any permutation; edge-packing projection one length-83 cycle, common fixed heads; no plaintext ties, all 1027 cells exposed',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})

if __name__=='__main__':print(json.dumps(main()))
