from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"data/corpus.json"
rows = json.loads(source.read_bytes())["full"]
m = 2147483647
scale = 83*4.656612875e-10

# The recurrence cycles through every nonzero state, so every bin
# is available as a future output under the unrestricted rule.
for divisor in (2,3,7,11,31,151,331):
    assert pow(16807,(m-1)//divisor,m)!=1
assert 2*3*3*7*11*31*151*331 == m-1


def literal(seed,row):
    previous = row[0]
    out = []
    for target in row[1:]:
        seen = {previous}
        while target not in seen:
            seed = seed*16807%m
            seen.add(int(seed*scale))
        out.append(len(seen)-1)
        previous = target
    return out


def validate(result):
    for file,digest in result["hashes"].items():
        assert sha256((root/file).read_bytes()).hexdigest()==digest
    lo,hi = result["range"]
    value = int(lo*scale)
    assert int((lo-1)*scale)<value==int((hi-1)*scale)<int(hi*scale)
    assert result["counts"][0]==hi-lo
    assert all(a>=b for a,b in zip(result["counts"],result["counts"][1:]))


first = json.loads((here/"result.json").read_bytes())
validate(first)
seen = {()}
for row in rows.values():
    body = tuple(row[1:])
    seen.update(body[:k] for k in range(1,len(body)+1))
built = [(first["eyes"][0],)]
for p,x in zip(first["parents"][1:],first["eyes"][1:]):
    built.append(built[p]+(x,))
assert len(built)==len(set(built))
assert set(built)==seen-{()}
assert sum(first["maxima"])==first["counts"][-1]
for maximum,state in first["witnesses"].items():
    assert max(max(literal(state,row[1:])) for row in rows.values())==int(maximum)

second = json.loads((here/"ties.json").read_bytes())
validate(second)
window = rows["W1"][40:76]
for gap in (11,12):
    generated = {(40+d+2*(d>=gap),70+d+2*(d>=gap)) for d in range(1,24)}
    assert set(map(tuple,second["ties"]))<=generated
for seed in second["witnesses"]:
    codes = literal(seed,window)
    assert codes[:5]==codes[30:]
print("PASS: exact range, complete prefix tree, literal witness checks and tie coordinates")
