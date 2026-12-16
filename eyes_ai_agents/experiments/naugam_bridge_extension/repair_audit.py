"""Audit head violations and physical keys with literal rotations."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random

from audit import step, reverse

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def full_word(key,eyes):
    word=[None]*len(eyes)
    a=tuple(key)
    for i in range(39,-1,-1):
        h=(a.index(eyes[i])-41)%83
        word[i]=h
        a=reverse(a,h)
    initial=a
    for i in range(len(eyes)):
        h=a.index(eyes[i])
        assert i>=40 or word[i]==h
        word[i]=h
        a=step(a,h)
    return initial,word


def plant():
    rng=Random(5022026)
    deck=tuple(rng.sample(range(83),83))
    heads=rng.choices(range(41),k=103)
    heads[70:96]=heads[40:66]
    output=[]
    for h in heads:
        output.append(deck[h])
        deck=step(deck,h)
    return output


def check(key,eyes,r):
    assert sorted(key)==list(range(83))
    initial,word=full_word(key,eyes)
    illegal=[(i,h) for i,h in enumerate(word) if h>=41]
    unequal=[abs(word[i]-word[i+30]) for i in range(40,66) if word[i]!=word[i+30]]
    assert len(illegal)==r["illegal"] and len(unequal)==r["unequal"]
    score=sum(4+min(h-40,83-h)*0.08 for _,h in illegal)
    score+=sum(6+min(dist,83-dist)*0.05 for dist in unequal)
    assert abs(score-r["score"])<1e-8
    if score==0:
        assert list(initial)==r["initial"] and word==r["word"]
    return illegal


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    cases={"plant":plant(),"W1":rows["W1"]}
    results={}
    files=("repair_result.json","beam_result.json","restart_result.json")
    for file in files:
        result=json.loads((HERE/file).read_bytes())
        assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in result["hashes"].items())
        results[file]={}
        for name,records in result["results"].items():
            records=[records] if isinstance(records,dict) else records
            for r in records:
                bad=check(r["center"],cases[name],r)
                if name=="W1" and r["score"]==0:
                    actual={}
                    for n,eyes in rows.items():
                        deck=tuple(r["initial"])
                        end=0
                        for x in eyes:
                            h=deck.index(x)
                            if h>=41:
                                break
                            end+=1
                            deck=step(deck,h)
                        actual[n]=end
                    assert actual==r["frozen_common_reset"]
                if r is min(records,key=lambda x:x["score"]):
                    results[file][name]=dict(illegal=bad,unequal=r["unequal"],score=r["score"])
            print(file,name,results[file][name])
    paths=(source,Path(__file__),HERE/"audit.py",*(HERE/n for n in files))
    payload=dict(results=results,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                         for p in paths})
    (HERE/"repair_audit.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
