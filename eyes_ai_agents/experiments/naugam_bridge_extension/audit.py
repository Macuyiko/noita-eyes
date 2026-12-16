"""Independent literal-deck proof of each frozen frontier bound."""
from hashlib import sha256
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def step(deck,h):
    a=list(deck)
    j=(h+33)%83
    a[h],a[j]=a[j],a[h]
    return tuple(a[75:]+a[:75])


def reverse(deck,h):
    a=list(deck[8:]+deck[:8])
    j=(h+33)%83
    a[h],a[j]=a[j],a[h]
    return tuple(a)


def impossible(w,word,known,side,length):
    if side==0:
        data=w[40-length:40][::-1]
        deck=tuple(range(83))
        heads=lambda a,x:(a.index(x)-41)%83
        update=reverse
    else:
        data=w[96:96+length]
        deck=tuple(range(83))
        for h in word:
            deck=step(deck,h)
        heads=lambda a,x:a.index(x)
        update=step
    count=0

    def visit(t,a,labels,used):
        nonlocal count
        count+=1
        while t<len(data) and data[t] in labels:
            h=heads(a,labels[data[t]])
            if h>=41:
                return False
            a=update(a,h)
            t+=1
        if t==len(data):
            return True
        x=data[t]
        window=a[41:82] if side==0 else a[:41]
        for origin in window:
            if origin not in used:
                h=heads(a,origin)
                if visit(t+1,update(a,h),labels|{x:origin},used|{origin}):
                    return True
        return False
    assert not visit(0,deck,known,set(known.values()))
    return count


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    result=json.loads((HERE/"result.json").read_bytes())
    assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in result["hashes"].items())
    w=rows["W1"]
    receipts={}
    for mode,case in result["results"].items():
        assert case["status"]=="COMPLETE"
        assert len(case["best"])==1
        left,right=case["best"][0]
        parent=json.loads((ROOT/"experiments/naugam_physical"/(mode+".json")).read_bytes())
        known={x:parent["deck"].index(x) for x in set(w[40:96])}
        candidate=next(c["entry"] for c in case["calls"]
                       if (c["left"],c["right"])==(left,right))
        assert all(candidate[p]==x for x,p in known.items())
        key=tuple(candidate)
        for eye in reversed(w[40-left:40]):
            h=(key.index(eye)-41)%83
            assert h<41
            key=reverse(key,h)
        a=key
        for i in range(40-left,96+right):
            eye=w[i]
            h=a.index(eye)
            assert h<41
            if 40<=i<96:
                assert h==parent["words"]["W1"][i-40]
            a=step(a,h)
        certificates=[impossible(w,parent["words"]["W1"],known,side,n+1)
                      for side,n in enumerate((left,right))]
        receipts[mode]=dict(maxima=[left,right],negative_search_nodes=certificates)
        print(mode,receipts[mode])
    paths=(source,HERE/"result.json",Path(__file__))
    payload=dict(results=receipts,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                          for p in paths})
    (HERE/"audit.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
