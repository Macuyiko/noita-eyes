"""Compare continuations of a frozen local relabeling across possible short insertions."""
import hashlib
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "data/corpus.json"
TRAIN, TEST = 24, 12


def chart(left, right):
    mapping = dict(zip(left, right))
    if len(mapping) != len(set(right)) or any(mapping[x] != y for x, y in zip(left, right)):
        return None
    if len(left) - len(mapping) < 3 or sum(x != y for x, y in zip(left, right)) < len(left) // 2:
        return None
    return mapping


def scores(left, right, i, j, mapping):
    result = {}
    for gap in range(-4, 5):
        a = i + max(0, -gap)
        b = j + max(0, gap)
        pairs = list(zip(left[a:a+TEST], right[b:b+TEST]))
        if len(pairs) != TEST:
            continue
        extended = mapping.copy()
        inverse = {v:k for k,v in mapping.items()}
        hits = set()
        for x,y in pairs:
            if extended.get(x,y) != y or inverse.get(y,x) != x:
                break
            if x in mapping:
                hits.add(x)
            extended[x] = y
            inverse[y] = x
        else:
            result[gap] = len(hits)
    return result


def survey(rows):
    calls = []
    windows = 0
    feasible = {g:[] for g in range(-4,5)}
    names = list(rows)
    for k,name in enumerate(names):
        left = rows[name]
        for other in names[k:]:
            right = rows[other]
            for i in range(1+TRAIN,len(left)-TEST-3):
                for j in range(1+TRAIN,len(right)-TEST-3):
                    if name == other and j-i < TRAIN+TEST+4:
                        continue
                    mapping = chart(left[i-TRAIN:i],right[j-TRAIN:j])
                    if mapping is None:
                        continue
                    windows += 1
                    s = scores(left,right,i,j,mapping)
                    for g,v in s.items():
                        feasible[g].append(v)
                    winners = [g for g,v in s.items() if v>=2]
                    if len(winners)==1 and winners[0] and 0 not in s:
                        gap = winners[0]
                        calls.append([name,i,other,j,gap,s[gap]])
    return windows,calls,feasible


def main():
    dataset=json.loads(SOURCE.read_bytes())
    rows=dataset["full"]
    rng=random.Random(1910)
    # Unique joint block permutation, same for all panels, preserving each
    # panel's frequencies, within-block words, and shared-column structure.
    def rearrange(order):
        out={}
        for name,row in rows.items():
            body=row[1:97]
            out[name]=row[:1]+sum((body[16*x:16*x+16] for x in order),[])+row[97:]
        return out
    assert min(map(len,rows.values()))>=97
    planted=[]
    for gap in range(1,5):
        train=list(range(18))+list(range(6))
        tail=[2,10,4,11,6,12,8,13,9,14,7,15]
        left=[82]+train+tail+[61]*4
        right=[82]+[x+20 for x in train]+[70+x for x in range(gap)]+[x+20 for x in tail]+[62]*4
        for a,b,expected in [(left,right,gap),(right,left,-gap)]:
            s=scores(a,b,25,25,chart(a[1:25],b[1:25]))
            assert list(s)==[expected] and s[expected]==12
            assert any(call[1:5]==[25,"B",25,expected] for call in survey({"A":a,"B":b})[1])
            planted.append(expected)
    target=survey(rows)
    controls=[]
    for _ in range(12):
        order=list(range(6))
        while True:
            rng.shuffle(order)
            if order!=list(range(6)) and all(o!=order for o,_,_ in controls):
                break
        w,c,_=survey(rearrange(order))
        controls.append((order,w,c))
    return dict(target=target,controls=controls,plant=planted,coordinates="raw, zero-based; body begins at 1; endpoints exclusive",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (SOURCE,Path(__file__))},key="arbitrary relabeling fitted on previous 24 cells, no encryption key")
if __name__=="__main__":
    result=main()
    HERE.joinpath("transparent_insertion.json").write_text(json.dumps(result,indent=2))
    print(result["target"],[(w,len(c)) for _,w,c in result["controls"]])

