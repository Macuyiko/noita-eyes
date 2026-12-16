"""Output-selected tables: retrospective transfer on previously unseen directed pairs."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from random import Random
import json
from statistics import mean

source=Path(__file__).parent.parent/"data/corpus.json"
rows=json.loads(source.read_bytes())["full"]
width=37


def arcs(rs):
    return {(a,b) for r in rs for a,b in zip(r[1:],r[2:])}


def keyfit(training):
    known=arcs(training)
    followers=[{y for x,y in known if x==c} for c in range(83)]
    best=None
    for attempt in range(24):
        rng=Random(1994000+attempt)
        order=sorted(range(83),key=lambda c:-len(followers[c])+rng.random()*4)
        groups=[]
        for c in order:
            choices=[]
            for j,(members,outputs) in enumerate(groups):
                if c in outputs or members&followers[c]:continue
                union=outputs|followers[c]
                if len(union)<=width and len(members)<83-width:
                    choices.append((len(followers[c]-outputs)+rng.random(),j))
            if choices:
                _,j=min(choices)
                groups[j][0].add(c)
                groups[j][1].update(followers[c])
            else:groups.append(({c},followers[c].copy()))
        rank=(len(groups),sum(len(b) for _,b in groups))
        if best is None or rank<best[0]:best=(rank,groups)
    groups=best[1]
    # Pad using training follower frequencies only, with numeric tie break.
    counts=Counter(b for r in training for b in r[2:])
    for members,out in groups:
        free=sorted(set(range(83))-members-out,key=lambda c:(-counts[c],c))
        out.update(free[:width-len(out)])
        assert len(out)==width and not members&out
    route={c:i for i,(g,o) in enumerate(groups) for c in g}
    tables=[sorted(out) for _,out in groups]
    start=next(i for i,t in enumerate(tables) if training[0][1] in t)
    for r in training:
        state=start
        for c in r[1:]:
            selector=tables[state].index(c)
            assert tables[state][selector]==c and c not in tables[route[c]]
            state=route[c]
    return dict(route=[route[c] for c in range(83)],tables=tables,start=start)


def control(edges,known,key,seed):
    rng=Random(seed)
    edge_list=sorted(edges)
    current=set(edges)
    hits=lambda e:e[1] in key["tables"][key["route"][e[0]]]
    score=sum(map(hits,edges))
    original=score
    scores=[]
    accepted=0
    for sweep in range(110):
        for _ in edge_list:
            i,j=rng.sample(range(len(edge_list)),2)
            a,b=edge_list[i];c,d=edge_list[j]
            u,v=(a,d),(c,b)
            if a==d or c==b or u in known or v in known or u in current or v in current:continue
            score+=int(hits(u))+int(hits(v))-int(hits((a,b)))-int(hits((c,d)))
            current.remove((a,b));current.remove((c,d))
            current.update((u,v))
            edge_list[i],edge_list[j]=u,v
            accepted+=1
        if sweep>=10:scores.append(score)
    assert Counter(a for a,b in edges)==Counter(a for a,b in current)
    assert Counter(b for a,b in edges)==Counter(b for a,b in current)
    return dict(total=len(edges),hits=original,control_mean=mean(scores),control_range=[min(scores),max(scores)],swaps=accepted)


def evaluate(data):
    full=keyfit(list(data.values()))
    scores={}
    for i,(n,r) in enumerate(data.items()):
        train=[s for m,s in data.items() if m!=n]
        known=arcs(train)
        unseen=arcs([r])-known
        k=keyfit(train)
        scores[n]=dict(**control(unseen,known,k,1994100+i),key_hash=sha256(json.dumps(k,sort_keys=True).encode()).hexdigest())
    baselines={}
    for i,(n,r) in enumerate(data.items()):
        train=[s for m,s in data.items() if m!=n]
        known=arcs(train)
        counts=Counter(c for s in train for c in s[2:])
        tables=[]
        for a in range(83):
            seen={y for x,y in known if x==a}
            free=sorted(set(range(83))-{a}-seen,key=lambda c:(-counts[c],c))
            tables.append(sorted(seen)+free[:width-len(seen)])
        baseline=dict(route=list(range(83)),tables=tables)
        assert all(len(t)==width for t in tables)
        baselines[n]=control(arcs([r])-known,known,baseline,1994100+i)
    families=[("E1","W1","E2"),("W2","E3","W3"),("E4","W4","E5")]
    group_folds={}
    for i,group in enumerate(families):
        train=[r for n,r in data.items() if n not in group]
        known=arcs(train);k=keyfit(train)
        for j,n in enumerate(group):
            group_folds[n]=control(arcs([data[n]])-known,known,k,1994300+3*i+j)
    return dict(key=full,key_hash=sha256(json.dumps(full,sort_keys=True).encode()).hexdigest(),folds=scores,frequency_baselines=baselines,group_folds=group_folds)


def plant():
    rng=Random(1994)
    labels=list(range(83));rng.shuffle(labels)
    route={c:i%10 for i,c in enumerate(labels)}
    tables=[rng.sample([c for c in range(83) if route[c]!=s],width) for s in range(10)]
    data={}
    for n,r in rows.items():
        state=0;data[n]=[r[0]]
        for t in range(1,len(r)):
            c=tables[state][0 if t==1 else rng.randrange(width)]
            data[n].append(c);state=route[c]
    return data


if __name__=="__main__":
    results={}
    for name,data in [("plant",plant()),("eyes",rows)]:
        result=evaluate(data);results[name]=result
        fs=list(result["folds"].values())
        print(name,len(result["key"]["tables"]),sum(f["hits"] for f in fs),sum(f["total"] for f in fs),sum(f["control_mean"] for f in fs),[round(f["hits"]-f["control_mean"],1) for f in fs])
        for label in ("frequency_baselines","group_folds"):
            fs=list(result[label].values())
            print(name,label,sum(f["hits"] for f in fs),sum(f["total"] for f in fs),sum(f["control_mean"] for f in fs))
    out=dict(results=results,coordinates="All nine bodies raw[1,end), training excludes receiver; distinct directed pairs previously unseen in the other eight. One-step acceptance given actual predecessor. Retrospective. Controls preserve evaluation degrees, simplicity, novelty, no loops with fixed training key. Overlapping folds and MCMC samples are dependent.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})
    Path(__file__).with_suffix(".json").write_text(json.dumps(out))
