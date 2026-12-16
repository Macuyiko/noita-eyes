from hashlib import sha256
import json
from pathlib import Path

import deep

HERE,ROOT = deep.HERE,deep.ROOT
K,SHIFT,WIDTH = 39,39,60
deep.WIDTH = WIDTH
deep.routes.LIMIT = 12_000


def read(row,key):
    reset,classes = key
    positions = {card:slot for slot,card in enumerate(reset)}
    heads = []
    for eye in row:
        head = positions[eye]
        if head>=K:
            break
        heads.append(head)
        for card,slot in positions.items():
            moved = (slot+SHIFT)%83
            positions[card] = 82+K-moved if classes[head] and moved>=K else moved
    return heads


if __name__=="__main__":
    source = ROOT/"data/corpus.json"
    paths = (source,HERE/"run.py",HERE/"deep.py",HERE/"SIXTY_PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    controls = {}
    record = dict(controls=controls,hashes=hashes)

    def save():
        (HERE/"sixty_result.json").write_text(json.dumps(record,indent=2)+"\n")

    for seed in (56060,56061):
        rows,digest = deep.plant(seed)
        case = deep.solve(rows,K,SHIFT)
        assert case["status"]!="UNSAT"
        if "key" in case:
            assert all(len(read(row,case["key"]))==WIDTH for row in rows)
        controls[seed] = dict(case=case,generating_key_hash=digest)
        save()
        print(seed,case["status"],case["seconds"],case["conflicts"],flush=True)
    negative = deep.solve([[0,0]],K,SHIFT)
    assert negative["status"]=="UNSAT"
    record["negative"] = negative
    if any("key" in c["case"] for c in controls.values()):
        raw = json.loads(source.read_bytes())["full"]
        assert sum(map(len,raw.values()))==1036
        rows = {n:r[1:] for n,r in raw.items()}
        case = deep.solve([row[:WIDTH] for row in rows.values()],K,SHIFT)
        if "key" in case:
            decoded = {n:read(r,case["key"]) for n,r in rows.items()}
            lengths = {n:len(heads) for n,heads in decoded.items()}
            assert min(lengths.values())>=WIDTH
            assert all(lengths[n]==deep.arithmetic.replay(r,K,SHIFT,case["key"]) for n,r in rows.items())
            edges = {tuple(rows[n][:i]) for n,length in lengths.items()
                     for i in range(WIDTH+1,length+1)}
            case["frozen"] = dict(decoded=decoded,lengths=lengths,distinct=len(edges),
                                   total=sum(lengths.values())-WIDTH*len(rows))
        record["target"] = case
        print("Target",case["status"],case["seconds"],case["conflicts"],flush=True)
    save()
