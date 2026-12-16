"""Literal deck replay and frozen two-sided W1 extension."""
from hashlib import sha256
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def turn(deck,head):
    assert 0<=head<41
    value=deck[head]
    partner=(head+33)%83
    deck[head],deck[partner]=deck[partner],deck[head]
    return deck[75:]+deck[:75],value


def undo(deck,value):
    head=(deck.index(value)-41)%83
    if head>=41:
        return None
    before=deck[8:]+deck[:8]
    partner=(head+33)%83
    before[head],before[partner]=before[partner],before[head]
    assert before[head]==value
    return before,head


def load(name):
    result=json.loads((HERE/name).read_bytes())
    assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in result["hashes"].items())
    return result


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    plant=load("plant.json")
    for n,word in plant["plant_words"].items():
        a=plant["plant_deck"].copy()
        for x,h in zip(plant["plant_full"][n],word,strict=True):
            a,y=turn(a,h)
            assert x==y
        for x,h in reversed(list(zip(plant["plant_full"][n],word,strict=True))):
            a,reverse_head=undo(a,x)
            assert reverse_head==h
        assert a==plant["plant_deck"]
    for mode in ("raw0","raw1"):
        result=load(mode+".json")
        s=int(mode[-1])
        assert result["calibration"]=={n:a[s:2*len(a)//3] for n,a in rows.items()}
    w=rows["W1"]
    results={}
    for mode in ("all26","gap11","gap12"):
        r=load(mode+".json")
        assert sorted(r["deck"])==list(range(83))
        a=r["deck"].copy()
        word=r["words"]["W1"]
        for h,x in zip(word,w[40:96],strict=True):
            a,y=turn(a,h)
            assert y==x
        skip=[] if mode=="all26" else [int(mode[-2:]),int(mode[-2:])+1]
        assert all(word[i]==word[i+30] for i in range(26) if i not in skip)
        left={}
        right={}
        for i in range(96,len(w)):
            h=a.index(w[i])
            if h>=41:
                break
            a,x=turn(a,h)
            assert x==w[i]
            right[i]=h
        a=r["deck"].copy()
        for i in range(39,-1,-1):
            hit=undo(a,w[i])
            if hit is None:
                break
            a,h=hit
            left[i]=h
        results[mode]=dict(left=left,right=right)
        print(mode,"left",len(left),"right",len(right))
    paths=(source,HERE/"FLANK_PLAN.md",Path(__file__),
           *(HERE/(n+".json") for n in ("plant","raw0","raw1","all26","gap11","gap12")))
    result=dict(results=results,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                        for p in paths})
    (HERE/"flanks.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__=="__main__":
    main()
