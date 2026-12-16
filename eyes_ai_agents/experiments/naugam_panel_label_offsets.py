"""Common deck with panel-specific additive label offsets: root feasibility and head divergence."""
import json
from hashlib import sha256
from pathlib import Path
from itertools import combinations
from naugam_relative_cuts import domains,match,trie
from naugam_root_neighbors import control

def screen(rows):
    ds=domains(trie(rows),[0]*len(rows),83,33,8,41)
    return bool(all(ds) and match(ds,83))

def normalized(rows,tag,s):
    return [[(c-s*(h-tag[0]))%83 for c in r] for r,h in zip(rows,tag)]

def floor_edits(word,d):
    # If second read agrees after first mismatch, the newly fixed card must
    # be the first output, its image, or its inverse image at the starting map.
    forced={0}
    if len(word)>1 and word[1] not in {word[0],(word[0]+d)%83,(word[0]-d)%83}:
        forced.add(1)
    # Necessary for every prefix: distinct equal-read labels trace edges of
    # the initial translation contained in the union of <=2 edges per past edit.
    for u in range(len(forced),len(word)+1):
        for other in combinations(sorted(set(range(len(word)))-forced),u-len(forced)):
            diff=forced|set(other)
            seen=set();spent=0
            for i,c in enumerate(word):
                if i in diff:spent+=1
                else:
                    seen.add(c)
                    if min(len(seen),82)>2*spent:break
            else:return u

def small_control():
    import random
    rng=random.Random(2010)
    for _ in range(6000):
        a=rng.sample(range(83),83);delta=rng.randrange(1,83)
        b=[(v+delta)%83 for v in a]
        count=0;seen=set();first=None
        for t in range(60):
            c=rng.randrange(83);i=a.index(c);j=b.index(c)
            if i==j:
                seen.add(c);assert min(len(seen),82)<=2*count
                if t==1:assert c in {first,(first+delta)%83,(first-delta)%83}
            else:count+=1
            if t==0:first=c
            for deck,h in [(a,i),(b,j)]:
                k=(h+33)%83;deck[h],deck[k]=deck[k],deck[h]
    return 6000

if __name__=="__main__":
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',Path(__file__),here/'naugam_relative_cuts.py',here/'naugam_root_neighbors.py']
    raw=json.loads(files[0].read_bytes())['full']; rows=[r[1:] for r in raw.values()]
    schedules={'stored_index':list(range(9)),'first_eye':[r[0] for r in raw.values()]}
    plant,deck=control(rows,33,8,41)
    for tag in schedules.values():
        coded=normalized(plant,tag,-7)
        assert normalized(coded,tag,7)==plant and screen(plant)
    census={n:[s for s in range(83) if screen(normalized(rows,tag,s))] for n,tag in schedules.items()}
    floors={}
    for i,j in [(0,1),(6,8)]:
        word=[]
        for a,b in zip(rows[i],rows[j]):
            if a!=b:break
            word.append(a)
        # Second-read rule depends only on whether +/-delta joins the first two labels.
        typical=next(d for d in range(1,83) if (word[1]-word[0])%83 not in [d,83-d])
        special=(word[1]-word[0])%83
        floors[str((i,j))]=dict(length=len(word),distinct=len(set(word)),ordinary=floor_edits(word,typical),exceptional=floor_edits(word,special),exceptional_offsets=[special,83-special])
    print({k:len(v) for k,v in census.items()},floors,flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(survivors=census,lower_bounds=floors,random_physics_checks=small_control(),coordinates="Common arbitrary initial permutation, panel card labels add slope times centered first eye or stored index modulo 83. D33 right S8 K41 for read-window screen; rank bounds need only input-selected transposition followed by common rotation. All raw1 panels previously exposed; no PT ties.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
