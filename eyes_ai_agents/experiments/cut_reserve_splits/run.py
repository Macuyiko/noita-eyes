from collections import Counter
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = ROOT/"experiments/cut_reserve_inventory"
spec = spec_from_file_location("arithmetic",PARENT/"run.py")
arithmetic = module_from_spec(spec)
spec.loader.exec_module(arithmetic)
arithmetic.LIMIT = 1.25
WIDTH = 26


def generate(k,shift):
    rng = Random(558+k)
    reset = rng.sample(range(83),83)
    classes = [rng.randrange(2) for _ in range(k)]
    common = [rng.randrange(k) for _ in range(5)]
    rows = []
    for size,stem in ((3,24),(2,6),(1,9),(3,20)):
        prefix = common+[rng.randrange(k) for _ in range(stem-len(common))]
        for _ in range(size):
            heads = prefix+[rng.randrange(k) for _ in range(WIDTH-stem)]
            deck = reset.copy()
            row = []
            for head in heads:
                row.append(deck[head])
                deck = deck[-shift:]+deck[:-shift]
                if classes[head]:
                    deck[k:] = reversed(deck[k:])
            rows.append(row)
    return rows,sha256(bytes(reset+classes)).hexdigest()


def continuation(rows,k,shift,key):
    lengths = {name:arithmetic.replay(row,k,shift,key) for name,row in rows.items()}
    assert min(lengths.values())>=WIDTH
    extra = {tuple(rows[name][:i]) for name,length in lengths.items()
             for i in range(WIDTH+1,length+1)}
    return dict(lengths=lengths,distinct=len(extra),total=sum(lengths.values())-WIDTH*len(rows))


def main():
    source = ROOT/"data/corpus.json"
    old = PARENT/"result.json"
    calibration = {}
    for k,shift in ((8,26),(39,39)):
        plant,digest = generate(k,shift)
        original = arithmetic.solve(plant,k,shift)
        renamed = arithmetic.solve([[(17*x+5)%83 for x in row] for row in plant],k,shift)
        assert all(case["status"]!="INFEASIBLE" for case in (original,renamed))
        calibration[f"{k},{shift}"] = dict(original=original,renamed=renamed,plant_hash=digest)
        print("plant",k,original["status"],renamed["status"],flush=True)
    negative = arithmetic.solve([[0,0]],8,26)
    assert negative["status"]=="INFEASIBLE"
    admitted = any("key" in group["original"] for group in calibration.values())
    rows = {n:r[1:] for n,r in json.loads(source.read_bytes())["full"].items()}
    assert sum(map(len,rows.values()))==1027
    fit = [r[:WIDTH] for r in rows.values()]
    prior = json.loads(old.read_bytes())["results"]
    pairs = sorted(tuple(map(int,name.split(","))) for name,case in prior.items() if "key" in case)
    assert len(pairs)==260
    counts = Counter()
    results = {}
    paths = (source,old,PARENT/"run.py",HERE/"PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}

    def save():
        (HERE/"result.json").write_text(json.dumps(dict(calibration=calibration,negative=negative,
            admitted=admitted,counts=counts,results=results,hashes=hashes),indent=2)+"\n")

    save()
    if not admitted:
        return
    for index,(k,shift) in enumerate(pairs,1):
        case = arithmetic.solve(fit,k,shift)
        if "key" in case:
            case["frozen"] = continuation(rows,k,shift,case["key"])
        counts[case["status"]] += 1
        results[f"{k},{shift}"] = case
        if index%20==0 or index==len(pairs):
            save()
            print(index,dict(counts),flush=True)


if __name__=="__main__":
    main()
