from collections import Counter, defaultdict
from hashlib import sha256
import itertools
import json
from pathlib import Path
from random import Random

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WIDTH=(73,81)


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def check_hashes(r):
    for name, wanted in r["hashes"].items():
        p=ROOT/"data"/name if name=="corpus.json" else HERE/name
        assert digest(p)==wanted,(str(p),wanted)


def planted(groups):
    rng=Random(608)
    deck=rng.sample(range(83),83)
    classes=[rng.randrange(2) for _ in range(39)]
    heads=[[rng.randrange(39) for _ in range(n)] for n in (78,93)]
    if heads[0][0]==heads[1][0]:
        heads[1][0]=(heads[1][0]+1)%39
    for group in groups:
        h=rng.randrange(39)
        for p,t in group:
            heads[p][t]=h
    rows=[]
    for word in heads:
        live=deck[:]
        row=[]
        for h in word:
            row.append(live[h])
            live=live[-39:]+live[:-39]
            if classes[h]:
                live[39:]=live[39:][::-1]
        rows.append(row)
    return rows


def calculate(rows,word,ties,flags=None):
    counts=defaultdict(Counter)
    visits=defaultdict(list)
    frames=[]
    start=0
    for p,(row,n) in enumerate(zip(rows,WIDTH,strict=True)):
        layout=list(range(83))
        for t,eye in enumerate(row[:n]):
            bit=word[start+t]
            frame=layout[:39]
            frames.append(frame)
            visits[eye].append((start+t,p,t))
            for h,s in enumerate(frame):
                if flags is None or flags[h]==bit:
                    counts[eye][s]+=1
            layout=layout[-39:]+layout[:-39]
            if bit:
                layout[39:]=layout[39:][::-1]
        start+=n
    peaks={x:max(counts[x].values(),default=0) for x in visits}
    missed=sum(len(pos)-peaks[x] for x,pos in visits.items())
    flat=list(itertools.chain.from_iterable(row[:n] for row,n in zip(rows,WIDTH,strict=True)))
    penalty=0
    for group in ties:
        flat_group=[t+(73 if p else 0) for p,t in group]
        assert len({word[t] for t in flat_group})==1
        choices=[]
        for h in range(39):
            if flags is not None and flags[h]!=word[flat_group[0]]:
                continue
            cost=sum(peaks[flat[t]]-counts[flat[t]][frames[t][h]] for t in flat_group)
            cost+=sum((flat[a]==flat[b])!=(frames[a][h]==frames[b][h])
                      for a,b in itertools.combinations(flat_group,2))
            choices.append(cost)
        penalty+=min(choices,default=10)
    failures=[]
    for x,pos in visits.items():
        if len(pos)>peaks[x]:
            failures.append(dict(eye=x,miss=len(pos)-peaks[x],visits=[(p,t+25) for _,p,t in pos],
                                 best_slots=sorted(s for s,n in counts[x].items() if n==peaks[x])))
    return (missed,penalty),failures


def replay(rows,key):
    deck,flags=key
    for row in rows:
        current=deck[:]
        for eye in row:
            h=current.index(eye)
            assert h<39
            current=current[-39:]+current[:-39]
            if flags[h]:
                current[39:]=current[39:][::-1]


def main():
    a=HERE/"fresh.json"
    b=HERE/"fresh_class.json"
    before=json.loads(a.read_bytes())
    after=json.loads(b.read_bytes())
    check_hashes(before)
    check_hashes(after)
    raw=json.loads((ROOT/"data/corpus.json").read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    synth=planted(before["groups"])
    data={"plant":synth,"target":[raw[p][25:] for p in ("W1","E2")],
          "renamed":[[(17*x+5)%83 for x in r] for r in synth]}
    replay(synth,before["plant_key"])
    known=before["known"]
    assert "key" in known
    for p,row in enumerate(synth):
        # The known fit is required through the fitted spans only.
        replay([row[:WIDTH[p]]],known["key"])
    n=0
    for label,r in before["results"].items():
        for saved in r:
            score,_=calculate(data[label],saved["schedule"],before["groups"])
            assert list(score)==saved["best"]
            if score==(0,0):
                assert saved["exact"]["status"]=="INFEASIBLE"
            n+=1
    m=0
    best=None
    for label,r in after["results"].items():
        for saved in r:
            score,fail=calculate(data[label],saved["schedule"],before["groups"],saved["flags"])
            assert list(score)==saved["best"]
            if label=="target" and (best is None or (sum(score),score)<(sum(best["score"]),best["score"])):
                best=dict(seed=saved["seed"],score=score,missing=fail)
            m+=1
    result=dict(hashes={p.name:digest(p) for p in
                       (a,b,Path(__file__),HERE/"FRESH_AUDIT_PLAN.md")},
                coordinates="zero-based header-inclusive raw; panel0 W1 panel1 E2",
                projection_checks=n,class_checks=m,best_target=best)
    (HERE/"fresh_audit.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(result)


if __name__=="__main__":
    main()
