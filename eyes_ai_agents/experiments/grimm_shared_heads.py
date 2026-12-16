"""Exhaust shared-prefix source assignments under fixed read heads and arbitrary shuffles."""
import hashlib
import itertools
import json
import random
from pathlib import Path
import numpy as np
from numba import njit
from allomorph_transcribing import passes
from source_prefix_tree.run import search as prefix_search

here=Path(__file__).resolve().parent
catalog=here/"source_prefix_tree/result.json"
corpus=here.parent/"data/corpus.json"
previous=json.loads(catalog.read_bytes())
raw={k:v[1:] for k,v in json.loads(corpus.read_bytes())["full"].items()}
pn=("E1","W1","E2")

@njit
def find(par,u):
    while par[u]!=u:
        par[u]=par[par[u]]
        u=par[u]
    return u

@njit
def closure(states,reads,labels,root_count,letter_count,shared):
    # One node per (instant, card position), represented sparsely as inverse
    # paths from letter heads to that card at the start of its panel.
    n=len(reads);cap=letter_count+83*root_count+1
    start=0
    for t in range(n):
        if t==0 or states[t]!=states[t-1]:start=t
        cap+=t-start
    # Sparse transition dictionary keyed by vertex and directed letter.
    edge={(-1,-1):-1}
    par=np.arange(cap)
    tags=np.full((cap,root_count+1),-1)
    for i in range(letter_count):tags[i,0]=i
    for i in range(root_count*83):tags[letter_count+i,1+i//83]=i%83
    size=letter_count+root_count*83
    start=0
    for t in range(n):
        if t==0 or states[t]!=states[t-1]:start=t
        u=find(par,reads[t])
        for i in range(t-1,start-1,-1):
            k=2*reads[i]+1
            v=edge[(u,k)] if (u,k) in edge else -1
            if v<0:
                v=size;size+=1
                edge[(u,k)]=v;edge[(v,k-1)]=u
            u=find(par,v)
        pending=[(u,letter_count+(0 if shared else 83*states[t])+labels[t])]
        while pending:
            a,b=pending.pop()
            a,b=find(par,a),find(par,b)
            if a==b:continue
            for k in range(root_count+1):
                if tags[a,k]>=0 and tags[b,k]>=0 and tags[a,k]!=tags[b,k]:return False
                tags[a,k]=max(tags[a,k],tags[b,k])
            par[b]=a
            for k in range(2*letter_count):
                y=edge[(b,k)] if (b,k) in edge else -1
                if y<0:continue
                x=edge[(a,k)] if (a,k) in edge else -1
                if x>=0:pending.append((x,y))
                else:edge[(a,k)]=y
    return True

def admitted(words,eyes,shared):
    chars=sorted(set("".join(words)))
    reads=np.array([chars.index(c) for w in words for c in w])
    states=np.repeat(np.arange(len(words)),list(map(len,words)))
    return bool(closure(states,reads,np.concatenate(eyes),1 if shared else len(words),len(chars),shared))

def run(text,cts,prefixes,depth=24):
    names=list(cts)
    result=dict(triples=0,self_pass=0,private=[],shared=[])
    for prefix in prefixes:
        starts=[];s=text.find(prefix)
        while s>=0:
            starts.append(s)
            s=text.find(prefix,s+1)
        domains=[]
        for name in names:
            domain=[]
            for s in starts:
                chunk=text[s:s+len(cts[name])]
                if len(chunk)!=len(cts[name]):continue
                codes=np.array([ord(c) for c in chunk])
                ok=bool(passes(codes,np.array(cts[name]),codes,83))
                domain.append((s,chunk,ok))
            domains.append(domain)
        for candidates in itertools.product(*domains):
            starts,words,oks=zip(*candidates)
            if len({w[depth] for w in words})!=len(words):continue
            result["triples"]+=1
            if not all(oks):continue
            result["self_pass"]+=1
            rows=list(cts.values())
            if admitted(words,rows,False):
                result["private"].append(starts)
                if admitted(words,rows,True):result["shared"].append(starts)
    return result

def plant():
    rows=previous["calibration"]["rows"]
    abc=sorted(set("".join(rows.values())))
    rng=random.Random(1708)
    moves={ch:rng.sample(range(83),83) for ch in abc}
    entry=rng.sample(range(83),83)
    cs={}
    for name,w in rows.items():
        deck=entry[:];cs[name]=[]
        for ch in w:
            cs[name].append(deck[abc.index(ch)])
            deck=[deck[i] for i in sorted(range(83),key=moves[ch].__getitem__)]
    text=previous["calibration"]["source"]
    result=run(text,{n:cs[n] for n in pn},[rows["E1"][:24]])
    assert tuple(text.index(rows[n]) for n in pn) in result["shared"]
    result["nine"]=extend(text,cs,result["shared"],prefix_search(text))
    assert result["nine"]["full_witness"]=={n:text.index(w) for n,w in rows.items()}
    return result

def extend(text,cts,triples,catalogue):
    qn=("E3","E4","W4","E5","W2","W3")
    cache={}
    stats=dict(compatible_prefix_pairs=0,search_nodes=0,full_witness=None)
    def valid(assignment):
        key=tuple(assignment.items())
        if key not in cache:
            w=[text[pos:pos+len(cts[n])] for n,pos in key]
            cache[key]=admitted(w,[cts[n] for n,_ in key],True)
        return cache[key]
    for triple in triples:
        p=triple[0]
        for item in catalogue["q_complete"]:
            q=item["prefix"]
            if text[p:p+2]!=q[:2] or text[p+2]==q[2]:continue
            stats["compatible_prefix_pairs"]+=1
            if stats["full_witness"] is not None:continue
            assignment=dict(zip(pn,triple))
            domains={}
            for name in qn:
                depth=5 if name in ("W2","W3") else 9 if name=="E3" else 20
                pre=q[:depth];pos=text.find(pre);domain=[]
                while pos>=0:
                    if pos+len(cts[name])<=len(text) and (depth==20 or text[pos+depth]!=q[depth]):
                        domain.append(pos)
                    pos=text.find(pre,pos+1)
                domains[name]=domain
            order=sorted(qn,key=lambda n:len(domains[n]))
            def visit(i):
                stats["search_nodes"]+=1
                if i==len(order):return assignment.copy()
                n=order[i]
                for pos in domains[n]:
                    same=("E4","W4","E5") if n in ("E4","W4","E5") else ("W2","W3") if n in ("W2","W3") else ()
                    fork=20 if n in ("E4","W4","E5") else 5
                    if any(m in assignment and text[assignment[m]+fork]==text[pos+fork] for m in same):continue
                    assignment[n]=pos
                    if valid(assignment):
                        hit=visit(i+1)
                        if hit:return hit
                    del assignment[n]
                return None
            stats["full_witness"]=visit(0)
    stats["checked_extensions"]=len(cache)
    stats["extensions"]=[dict(offsets=dict(key),passes=val) for key,val in cache.items()]
    return stats

out={"plant":plant()}
hashes={}
for mode in ("fi_letters","fi_space","en_letters"):
    if mode=="en_letters":
        path=here/"english_grimm_source/en_letters.txt"
        text=path.read_text().strip().lower()
        catalogue=prefix_search(text)
    else:
        path=here.parent/previous["normalized"][mode]["path"]
        text=path.read_text(encoding="utf-8")
        assert hashlib.sha256(path.read_bytes()).hexdigest()==previous["normalized"][mode]["sha256"]
        catalogue=previous["sources"][mode]
    prefixes=[r["prefix"] for r in catalogue["p24"]]
    hashes[mode]=hashlib.sha256(path.read_bytes()).hexdigest()
    out[mode]=run(text,{n:raw[n] for n in pn},prefixes)
    print(mode,[(k,len(v) if isinstance(v,list) else v) for k,v in out[mode].items()],flush=True)
    out[mode]["nine"]=extend(text,raw,out[mode]["shared"],catalogue)
    print({k:v for k,v in out[mode]["nine"].items() if k!="extensions"},flush=True)
out["scope"]="All nine bodies raw[1,end), external header. Full common-prefix tree. Forward contiguous text, free offsets, one character per eye including spaces for fi_space. Common entry, arbitrary permutation per character and injective fixed head per character. Positive closure permits extra slots. Exposed corpus; first complete witness or exhaustion."
out["hashes"]={**hashes,**{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (corpus,catalog,Path(__file__),here/"source_prefix_tree/run.py",here/"allomorph_transcribing.py")}}
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
