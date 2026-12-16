"""Fold return paths and read all forced one-step maps between letter heads."""
import hashlib
import json
import random
from pathlib import Path

here=Path(__file__).resolve().parent
source=here/"mead_class_screen.md"
corpus=here.parent/"data/corpus.json"
previous=here/"sparse_joint_crib.json"
mead=source.read_text().split("Plaintext candidate: ")[1].splitlines()[0]
waite="Sublimethatwhichisthelowest,andmakethatwhichisthehighest,thelowest."
full=json.loads(corpus.read_bytes())["full"]
ct=[full["E4"][1:119],full["E1"][32:99]]
letters=sorted(set(mead+waite))

def forced(texts,rows,group,selected=None):
    # Every consecutive pair of sightings of the same card imposes a path
    # from one known head to another. Different panels have separate decks.
    # These equations suffice for a forced transport; ignoring distinct card
    # labels may relax consistency but cannot invent an implication.
    par=list(range(len(letters)))
    edges=[[-1]*4 for _ in par]
    def find(u):
        while par[u]!=u:
            par[u]=par[par[u]]
            u=par[u]
        return u
    paths=[]
    for panel,(txt,data) in enumerate(zip(texts,rows)):
        last={}
        for i,c in enumerate(data):
            if c in last:paths.append((panel,last[c],i))
            last[c]=i
    if selected is not None:paths=selected
    for panel,i,j in paths:
        txt=texts[panel]
        u=find(letters.index(txt[i]))
        for ch in txt[i:j]:
            k=2*int(ch in group)
            if edges[u][k]<0:
                v=len(par)
                par.append(v)
                edges.append([-1]*4)
                edges[u][k]=v
                edges[v][k+1]=u
            u=find(edges[u][k])
        todo=[(u,letters.index(txt[j]))]
        while todo:
            u,v=map(find,todo.pop())
            if u==v:continue
            par[v]=u
            for k,y in enumerate(edges[v]):
                x=edges[u][k]
                if y>=0 and x>=0:todo.append((x,y))
                elif y>=0:edges[u][k]=y
    lookup={find(i):ch for i,ch in enumerate(letters)}
    assert len(lookup)==len(letters)
    bigrams=[]
    for i,ch in enumerate(letters):
        v=edges[find(i)][2*int(ch in group)]
        if v>=0 and find(v) in lookup:bigrams.append(ch+lookup[find(v)])
    return bigrams,paths

def test(texts,rows,groups):
    out={}
    for group in groups:
        pairs,paths=forced(texts,rows,group)
        examples={}
        for pair in pairs:
            core=paths.copy()
            for p in paths:
                trial=[q for q in core if q!=p]
                if pair in forced(texts,rows,group,trial)[0]:core=trial
            examples[pair]=core
            assert all(pair not in forced(texts,rows,group,[q for q in core if q!=p])[0] for p in core)
            assert all(pair not in txt for txt in texts)
        out[group]=examples
    return out

def guarded_plant(seed,group):
    rng=random.Random(seed)
    moves=[]
    for g in (False,True):
        active=[i for i,c in enumerate(letters) if (c in group)==g]
        p=dict(zip(active,rng.sample(range(len(letters),83),len(active))))
        fill=iter(rng.sample(sorted(set(range(83))-set(p.values())),83-len(active)))
        moves.append([p[i] if i in p else next(fill) for i in range(83)])
    rows=[]
    for txt in (mead,waite):
        deck=rng.sample(range(83),83)
        vals=[]
        for c in txt:
            vals.append(deck[letters.index(c)])
            perm=moves[int(c in group)]
            deck=[deck[i] for i in sorted(range(83),key=perm.__getitem__)]
        rows.append(vals)
    return rows

baseline=json.loads(previous.read_bytes())
old=sorted(set(waite))
renamed="".join(old[(old.index(c)+1)%len(old)] for c in waite)
result={}
for name,texts in (("target",(mead,waite)),("renamed",(mead,renamed))):
    groups=baseline[name][3]["joint"]
    result[name]=test(texts,ct,groups)
for g in ("ent","enw"):
    for seed in range(8):
        assert not forced((mead,waite),guarded_plant(seed,g),g)[0]
result["scope"]="Return equations only. Core triples are panel index (0=E4,1=E1) and inclusive cell endpoints relative to E4 raw1, E1 raw32. Fixed common injective heads, two permutation rows, private entries. No-doubles is universal only when explicitly imposed. Previously exposed."
result["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,corpus,previous,Path(__file__))}
Path(__file__).with_suffix(".json").write_text(json.dumps(result))
print({g:{b:len(c) for b,c in pairs.items()} for g,pairs in result["target"].items()})
print("renamed",[(g,len(pairs)) for g,pairs in result["renamed"].items()])
