from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path

from sixty import HERE, ROOT, deep, read

source = ROOT/"data/corpus.json"
fitted = HERE/"deep_result.json"
rows = {n:r[1:] for n,r in json.loads(source.read_bytes())["full"].items()}
assert sum(map(len,rows.values()))==1027
record = json.loads(fitted.read_bytes())["result"]
key = record["key"]
seen = {eye for row in rows.values() for eye in row[:40]}
used = {head for row in rows.values() for head in read(row[:39],key)}
free_slots = [slot for slot,eye in enumerate(key[0]) if eye not in seen]
free_classes = sorted(set(range(39))-used)
assert len(free_slots)==3 and len(free_classes)==1

results = []
for spare in permutations(key[0][slot] for slot in free_slots):
    for new_classes in product((0,1),repeat=len(free_classes)):
        reset,classes = (part.copy() for part in key)
        for slot,eye in zip(free_slots,spare):
            reset[slot] = eye
        for head,bit in zip(free_classes,new_classes):
            classes[head] = bit
        completion = [reset,classes]
        lengths = {n:len(read(row,completion)) for n,row in rows.items()}
        assert lengths=={n:deep.arithmetic.replay(row,39,39,completion) for n,row in rows.items()}
        assert min(lengths.values())>=40
        results.append(dict(spare=spare,classes=new_classes,lengths=lengths,
                            key_hash=sha256(bytes(reset+classes)).hexdigest()))
assert len(results)==12
always_fail = [n for n in rows if all(c["lengths"][n]==40 for c in results)]
best = max(sum(c["lengths"].values())-360 for c in results)
print("All completions",len(results),"first-boundary failures",always_fail,"best",best)
paths = (source,fitted,HERE/"COMPLETION_PLAN.md",HERE/"sixty.py",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"completion_result.json").write_text(json.dumps(dict(results=results,
    always_fail=always_fail,best=best,hashes=hashes),indent=2)+"\n")
