from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"data/corpus.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
paths = [source,Path(__file__)]
records = {}
for name in ("repair_result","copy_repair_result"):
    path = here/(name+".json")
    paths.append(path)
    record = json.loads(path.read_bytes())
    for key,digest in record["hashes"].items():
        assert sha256((root/key).read_bytes()).hexdigest()==digest
    records[name] = record["results"]
rows = [raw["W1"][40:],raw["E2"][45:]]
prefix = [raw["W1"][1:40],raw["E2"][1:45]]


def verify(witness,seed,gap):
    resets,classes = witness["key"]
    assert sha256(bytes(sum(resets,[])+classes)).hexdigest()==witness["key_hash"]
    heads = []
    for row,entry,bits,fit,n in zip(rows,resets,witness["bits"],seed,(58,61)):
        assert sorted(entry)==list(range(83))
        deck = entry.copy()
        seq = []
        word = 0
        for i,eye in enumerate(row):
            h = deck.index(eye)
            assert h<39
            seq.append(h)
            word |= classes[h]<<i
            for _ in range(39):
                deck.insert(0,deck.pop())
            if classes[h]:
                deck[39:] = deck[39:][::-1]
        assert word==bits and bits&((1<<n)-1)==fit
        heads.append(seq)
    assert heads==witness["heads"]
    w,e = heads
    return [[w[j+2*(j>=gap)],w[30+j+2*(j>=gap)],e[j],e[35+j]] for j in range(24)]


def reverse_depth(row,entry,classes):
    active = {tuple(entry)}
    for depth,eye in enumerate(reversed(row)):
        following = set()
        for deck in active:
            for bit in (0,1):
                before = []
                for pos in range(83):
                    after_cut = (pos+39)%83
                    after_flip = 121-after_cut if bit and after_cut>=39 else after_cut
                    before.append(deck[after_flip])
                h = before.index(eye)
                if h<39 and classes[h]==bit:
                    following.add(tuple(before))
        if not following:
            return depth
        active = following
    return len(row)


summary = {}
verified = 0
for name,original in records["repair_result"].items():
    gap = int(name)
    for policy,case in original.items():
        assert case["status"]=="SAT"
        fit = case["attempts"][-1]
        w = fit["witness"]
        heads = verify(w,fit["seed"],gap)
        mismatches = [i for i,group in enumerate(heads) if len(set(group))!=1]
        assert mismatches==w["mismatch"]
        assert set(mismatches)<=set(map(int,policy.split(",")))
        resets,classes = w["key"]
        for row,deck,saved in zip(prefix,resets,w["backward"]):
            assert not saved["capped"]
            assert reverse_depth(row,deck,classes)==saved["maximum"]
        verified += 1
    singleton = []
    for case in records["copy_repair_result"][name]:
        if case["status"]!="SAT":
            assert all(r["status"]=="INFEASIBLE" for r in case["tried"])
            continue
        fit = case["tried"][-1]
        w = fit["witness"]
        heads = verify(w,fit["seed"],gap)
        offset = case["offset"]
        assert [i for i,group in enumerate(heads) if len(set(group))!=1]==[offset]
        assert heads[offset]==w["exception_values"]
        assert all(len({heads[offset][i] for i in block})==1 for block in case["blocks"])
        if len(case["blocks"])==1:
            excluded = next(i for i in range(4) if i not in case["blocks"][0])
            resets,classes = w["key"]
            singleton.append(dict(offset=offset,copy=excluded,
                backward=[reverse_depth(row,deck,classes) for row,deck in zip(prefix,resets)]))
        verified += 1
    summary[gap] = singleton
    print(gap,singleton,flush=True)
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"repair_audit.json").write_text(json.dumps(dict(verified=verified,singleton=summary,
                                                    hashes=hashes),indent=2)+"\n")
print("PASS:",verified,"independent forward and backward checks")
