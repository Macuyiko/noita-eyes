"""Independently test each tie in isolation with symbolic deck cards."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def check(eyes, start, ties):
    # Join the mandatory heads by collecting and merging intersecting sets.
    groups = []
    for i in range(start,len(eyes)):
        earlier = [k for k in range(start,i) if eyes[k]==eyes[i]]
        if earlier:
            groups.append({i,earlier[-1]+1})
    groups.extend(set(g) for g in ties)
    components = []
    for group in groups:
        hit = [g for g in components if g & group]
        components = [g for g in components if not g & group]
        components.append(group.union(*hit))
    index = {i:min(g) for g in components for i in g}
    slots = {}
    hub = -1
    first, second = {}, {}
    for i in range(start,len(eyes)):
        h=index.get(i,i)
        card=slots.get(h,h)
        slots[h],hub=hub,card
        eye=eyes[i]
        if card in first and eyes[first[card]]!=eye:
            return [first[card],i,"same card, different eye"]
        if eye in second and second[eye][0]!=card:
            return [second[eye][1],i,"same eye, different card"]
        first.setdefault(card,i)
        second.setdefault(eye,(card,i))
    return None


def main():
    result=json.loads((HERE/"result.json").read_bytes())
    assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in result["hashes"].items())
    rows=json.loads((ROOT/"data/corpus.json").read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    all_checks={}
    for gap in (11,12):
        for start in (0,1):
            assert all(check(rows[n],start,[]) is None for n in ("E2","W1"))
            blocked=[]
            for k in range(26):
                e=k if k<24 else None
                w=k+2*(k>=gap) if k<24 else gap+k-24
                bad={}
                if e is not None:
                    failure=check(rows["E2"],start,[(45+e,80+e)])
                    if failure:
                        bad["E2"]=failure
                failure=check(rows["W1"],start,[(40+w,70+w)])
                if failure:
                    bad["W1"]=failure
                assert bad
                blocked.append(bad)
            repeat=check(rows["W1"],start,[(40+gap,41+gap)])
            assert repeat is not None
            all_checks[f"{gap}:{start}"]=dict(blocked=blocked,repeated_gap=repeat)
            print(gap,start,Counter("+".join(r) for r in blocked),repeat)
    for r in result["records"]:
        if r["mode"]=="local" and r["result"]["status"]=="SAT":
            mode=r["result"]
            for key,n,s in (("0","E2",45),("1","E2",80),("2","W1",40),("3","W1",70)):
                deck=mode["decks"][key].copy()
                for h,eye in zip(mode["heads"][key],rows[n][s:s+24+2*(n=="W1")],strict=True):
                    deck[h],deck[-1]=deck[-1],deck[h]
                    assert deck[-1]==eye
    paths=(HERE/"result.json",ROOT/"data/corpus.json",Path(__file__))
    receipt=dict(cases=all_checks,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                        for p in paths})
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2)+"\n")


if __name__=="__main__":
    main()
