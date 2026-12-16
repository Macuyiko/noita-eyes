from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
saved = json.loads((here/"minimum.json").read_bytes())
for path,digest in saved["hashes"].items():
    assert sha256((root/path).read_bytes()).hexdigest()==digest
row = json.loads((root/"data/corpus.json").read_bytes())["full"]["E1"]
for start,result in saved["results"].items():
    data = row[int(start):]
    state = result["witness"]
    max_rank = 0
    for previous,target in zip(data,data[1:]):
        seen = {previous}
        while target not in seen:
            state = state*16807%2147483647
            seen.add(int(state*(83*4.656612875e-10)))
        max_rank = max(max_rank,len(seen)-1)
    assert max_rank==result["minimum"]==70
    print("PASS: literal set replay",start,max_rank)
