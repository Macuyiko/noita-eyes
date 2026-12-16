from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
result = json.loads((here/"result.json").read_bytes())
for path,digest in result["hashes"].items():
    assert sha256((root/path).read_bytes()).hexdigest()==digest
raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
case = json.loads((root/"experiments/cut_reserve_boolean/deep_result.json").read_bytes())["result"]
reset,classes = case["key"]
assert sha256(bytes(reset+classes)).hexdigest()==result["key_hash"]
unique = {}
for name,heads in result["decoded"].items():
    assert len(heads)==40 and all(0<=h<39 for h in heads)
    deck = reset.copy()
    ciphertext = []
    for h in heads:
        ciphertext.append(deck[h])
        unique.setdefault(tuple(ciphertext),h)
        assert unique[tuple(ciphertext)]==h
        for _ in range(39):
            deck.insert(0,deck.pop())
        if classes[h]:
            deck[39:] = [deck[i] for i in range(82,38,-1)]
    assert ciphertext==raw[name][1:41]
assert len(unique)==result["edges"]==251
freq = Counter(unique.values())
for lang,k in (("en",27),("fi",30)):
    info = result["results"][lang]
    rare = len(unique)-sum(n for _,n in freq.most_common(k))
    doubles = sum(unique.get(p[:-1])==v for p,v in unique.items())
    observed = dict(distinct=len(freq),outside=rare,doubles=doubles)
    assert observed==info["observed"]
    assert len(info["controls"])==256
    assert info["at_least"]=={name:sum(sample[name]>=n for sample in info["controls"])
                              for name,n in observed.items()}
print("PASS: all nine forward replays and 251 deduplicated read edges")
