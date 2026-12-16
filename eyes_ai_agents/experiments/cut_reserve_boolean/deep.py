from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = spec_from_file_location("boolean_routes",HERE/"run.py")
routes = module_from_spec(spec)
spec.loader.exec_module(routes)
arithmetic,solve = routes.arithmetic,routes.solve

K = 39
SHIFT = 39
WIDTH = 40


def plant(seed):
    rng = Random(seed)
    reset = rng.sample(range(83),83)
    classes = [rng.randrange(2) for _ in range(K)]
    rows = []
    common = [rng.randrange(K) for _ in range(5)]
    for cohort,stem in ((3,24),(2,6),(1,9),(3,20)):
        prefix = common+[rng.randrange(K) for _ in range(stem-5)]
        for _ in range(cohort):
            deck = reset.copy()
            row = []
            for h in prefix+[rng.randrange(K) for _ in range(WIDTH-stem)]:
                row.append(deck[h])
                deck = deck[-SHIFT:]+deck[:-SHIFT]
                if classes[h]:
                    deck[K:] = reversed(deck[K:])
            rows.append(row)
    return rows,sha256(bytes(reset+classes)).hexdigest()


if __name__=="__main__":
    controls = {}
    for seed in (56040,56041):
        rows,digest = plant(seed)
        result = solve(rows,K,SHIFT)
        assert result["status"]!="UNSAT"
        controls[seed] = dict(result=result,key_hash=digest)
        print("Plant",seed,result["status"],result["seconds"],flush=True)
    negative = solve([[0,0]],K,SHIFT)
    assert negative["status"]=="UNSAT"
    source = ROOT/"data/corpus.json"
    result = None
    if all(item["result"]["status"]=="SAT" for item in controls.values()):
        raw = json.loads(source.read_bytes())["full"]
        assert sum(map(len,raw.values()))==1036
        rows = {n:r[1:] for n,r in raw.items()}
        result = solve([r[:WIDTH] for r in rows.values()],K,SHIFT)
        if "key" in result:
            lengths = {n:arithmetic.replay(row,K,SHIFT,result["key"]) for n,row in rows.items()}
            assert min(lengths.values())>=WIDTH
            edges = {tuple(rows[n][:i]) for n,length in lengths.items()
                     for i in range(WIDTH+1,length+1)}
            result["frozen"] = dict(lengths=lengths,distinct=len(edges),
                                    total=sum(lengths.values())-WIDTH*len(rows))
        print("Target",result["status"],result["seconds"],flush=True)
    paths = (source,HERE/"run.py",HERE/"DEEP_PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"deep_result.json").write_text(json.dumps(dict(controls=controls,
        negative=negative,result=result,hashes=hashes),indent=2)+"\n")
