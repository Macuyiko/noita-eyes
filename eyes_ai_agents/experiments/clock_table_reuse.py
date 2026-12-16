"""Palette reuse lower bounds, then exact transient/period clock for frozen roots."""
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
import json

root = Path(__file__).parent
source = root.parent/"data/corpus.json"
previous = root/"clock_setup_cover.json"
raw = json.loads(source.read_bytes())["full"]
key = json.loads(previous.read_bytes())["results"]["eyes_extended"]["key"]
moves = {x:c[(j+1)%len(c)] for c in key["cycles"] for j,x in enumerate(c)}
decks = []
for k in key["counts"]:
    d=list(range(83))
    for _ in range(k):
        d=[moves[x] for x in d]
    decks.append(d)


def analyze(panel_slots):
    size=max(map(len,panel_slots))
    required=[{row[t] for row in panel_slots if t<len(row)} for t in range(size)]
    neighbors=[set.union(*(required[j] for j in (t-1,t+1) if 0<=j<size)) for t in range(size)]
    edges=[set() for _ in range(size)]
    for a,b in combinations(range(size),2):
        if required[a]&neighbors[b] or required[b]&neighbors[a]:
            edges[a].add(b)
            edges[b].add(a)
    rng=Random(1992)
    best=[]
    for seed in range(256):
        remaining=set(range(size))
        clique=[]
        while remaining:
            v=max(sorted(remaining),key=lambda j:len(edges[j]&remaining)+rng.random()*4)
            remaining &= edges[v]
            clique.append(v)
        if len(clique)>len(best):
            best=sorted(clique)
    assert all(b in edges[a] for a,b in combinations(best,2))
    # Deterministic path from a reset either has no observed repeat, or a
    # tail followed by a cycle. Add the cycle wrap even for the final tick.
    for states in range(1,size+1):
        for tail in range(states):
            period=states-tail
            read=[set() for _ in range(states)]
            for t,needed in enumerate(required):
                state=t if t<tail else tail+(t-tail)%period
                read[state].update(needed)
            successor=list(range(1,states))+[tail]
            if any(read[i]&read[j] for i,j in enumerate(successor)):
                continue
            return dict(clique_raw=[t+1 for t in best],states=states,tail=tail,period=period),read,successor
    raise ValueError("No compatible wrap")


def full_clock(domains,succ):
    tables=[set(xs) for xs in domains]
    for i,tab in enumerate(tables):
        adj={succ[i]}|{j for j,s in enumerate(succ) if s==i}
        free=sorted(set(range(83))-tab-set.union(*(tables[j] for j in adj)))
        tab.update(free[:26-len(tab)])
    return [sorted(p) for p in tables]


if __name__=="__main__":
    bodies=[row[1:] for row in raw.values()]
    fixed=[[d[c] for c in row] for row,d in zip(bodies,decks)]
    # Give each panel a private name space. Any remaining collision is
    # within one panel and survives every arbitrary permutation of its deck.
    private=[[83*i+c for c in row] for i,row in enumerate(bodies)]
    summaries={}
    for name,p in [("private",private),("fixed",fixed)]:
        summary,needed,succ=analyze(p)
        summaries[name]=summary
        if name=="fixed":
            tables=full_clock(needed,succ)
            assert all(len(tab)==26 and set(tab).isdisjoint(tables[succ[i]]) for i,tab in enumerate(tables))
            words=[]
            for row,d in zip(bodies,decks):
                t=0
                word=[]
                for c in row:
                    outs=[d.index(h) for h in tables[t]]
                    word.append(outs.index(c))
                    t=succ[t]
                words.append(word)
            for ids,end in [((0,1,2),24),((6,7,8),20)]:
                assert len({tuple(words[i][:end]) for i in ids})==1
            summary["tables"]=tables
        print(name,len(summary["clique_raw"]),summary["states"],summary["tail"],summary["period"])
    plant=[[((t%3)*26+(t+j*3)%26) for t in range(len(row))] for j,row in enumerate(bodies)]
    trial,_,_=analyze(plant)
    assert trial["states"]<=3 and len(trial["clique_raw"])<=3
    out=dict(results=summaries,plant=trial,coordinates="Full raw[1,end), previously exposed. State starts at raw1; tail is count of initial noncycling states. Private case necessary only, fixed case physically replayed. Clique is a certified lower bound, not asserted maximum.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,previous,Path(__file__))})
    Path(__file__).with_suffix(".json").write_text(json.dumps(out))
