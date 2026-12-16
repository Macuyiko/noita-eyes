import hashlib
from itertools import product
import json
from pathlib import Path

here=Path(__file__).resolve().parent
root=here.parents[1]
r=json.loads((here/"result.json").read_bytes())
s=json.loads((here/"subsets.json").read_bytes())
for report in (r,s):
    for p,h in report["hashes"].items():
        assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h

def check_composition(maps,witness):
    letters=[dict(m) for m in maps]
    letters=[v for m in letters for v in (m,{b:a for a,b in m.items()})]
    if witness is not None:
        _,word,fixed,moved=witness
        for a,b in [(v,v) for v in fixed]+list(map(tuple,moved)):
            x=a
            for i in word:
                x=letters[i][x]
            assert x==b
        assert len(fixed)>=3 and moved
        return
    for length in range(1,6):
        for word in product(range(len(letters)),repeat=length):
            if any((a^1)==b for a,b in zip(word,word[1:])):
                continue
            f=letters[word[0]]
            for i in word[1:]:
                f={a:letters[i][b] for a,b in f.items() if b in letters[i]}
                if len(f)<4:
                    break
            assert sum(a==b for a,b in f.items())<3 or all(a==b for a,b in f.items())

for name,c in r["results"].items():
    for pairs,pred in zip(c["maps"],c["rank"],strict=True):
        assert pairs[:3]==pred["anchor"]
        x,y=zip(*pairs)
        def normalized(points):
            a,b,c=points[:3]
            return [(v-a)*pow((v-c)%83,-1,83)*(b-c)*pow((b-a)%83,-1,83)%83 for v in points[3:]]
        failed=[p for p,a,b in zip(pairs[3:],normalized(x),normalized(y),strict=True) if a!=b]
        assert failed==pred["failures"]
    check_composition(c["maps"],c["composition"]["witness"])
for c in s["cases"]:
    m=[r["results"]["registered"]["maps"][i] for i in c["ids"]]
    check_composition(m,c["witness"])
print("PASS independent projective ratios, witnesses and all bounded negative screens")
