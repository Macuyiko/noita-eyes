from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = spec_from_file_location("caboose_routes",HERE/"run.py")
engine = module_from_spec(spec)
spec.loader.exec_module(engine)
ROOT,N = engine.ROOT,engine.N
decode,encode,plant,solve,times = (engine.decode,engine.encode,engine.plant,
                                  engine.solve,engine.times)

parent = HERE/"result.json"
source = ROOT/"data/corpus.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
tails = [raw["W1"][40:],raw["E2"][45:]]
rows = [tails[0][:56],tails[1][:59]]
results = {}
paths = (source,parent,HERE/"RENAME_PLAN.md",HERE/"run.py",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
for name,case in json.loads(parent.read_bytes())["results"].items():
    if case["target"] is not None or case["renamed"]["status"]!="SAT":
        continue
    gap = int(name)
    planted,digest = plant(gap)
    assert digest==case["plant_hash"]
    key = case["renamed"]
    inverse = {((17*x+5)%N):x for x in range(N)}
    resets = [[inverse[x] for x in deck] for deck in key["resets"]]
    classes = key["classes"]
    heads = [decode(row,deck,classes) for row,deck in zip(planted,resets)]
    assert heads==key["heads"]
    assert [encode(seq,deck,classes) for seq,deck in zip(heads,resets)]==planted
    groups = times(gap)
    assert all(len({heads[p][i] for p,i in group})==1 for group in groups)
    result = solve(rows,groups)
    if "resets" in result:
        result["frozen_lengths"] = [len(decode(row,key,result["classes"]))
                                    for row,key in zip(tails,result["resets"])]
    print("target",gap,result["status"],result["seconds"],flush=True)
    results[name] = dict(target=result,
        unrenamed_key_hash=sha256(bytes(resets[0]+resets[1]+classes)).hexdigest())
(HERE/"renamed_result.json").write_text(json.dumps(dict(results=results,hashes=hashes),
                                                  indent=2)+"\n")
