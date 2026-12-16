from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
import json
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
root = here.parents[1]
old = root/"experiments/chaocipher_near_slots"
model = old/"compiled.py"
spec = spec_from_file_location("compiled_replay",model)
compiled = module_from_spec(spec)
spec.loader.exec_module(compiled)


def canonical(active):
    return min(tuple(sorted((p-a)%83 for p in active)) for a in active)


def orbit(active,slot):
    queue = [active]
    seen = {active}
    for state in queue:
        for i in state:
            old = [p in state for p in range(83)]
            deck = old[i+1:]+old[:i+1]
            deck.insert(slot,deck.pop(2))
            target = canonical(tuple(p for p,val in enumerate(deck) if val))
            assert all((p+1)%83 not in target for p in target)
            if target not in seen:
                seen.add(target)
                queue.append(target)
    return sorted(seen)


def main():
    source = root/"data/corpus.json"
    raw = json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    previous = json.loads((old/"full.json").read_bytes())
    for path,digest in previous["hashes"].items():
        assert sha256((root/path).read_bytes()).hexdigest()==digest
    unknown = [(int(slot),tuple(case["right"])) for slot,cases in previous["results"].items()
               for case in cases if case["status"]=="UNKNOWN"]
    assert len(unknown)==9
    slot,right = unknown[0]
    planted = np.array(compiled.encode(list(range(83)),list(right),slot,32))
    assert compiled.search(planted,np.array(right),slot,5000000)[0]==1
    window = np.array(raw["W1"][20:52])
    cases = []
    tested = {}
    for slot,right in unknown:
        reachable = orbit(right,slot)
        result = []
        for member in reachable:
            key = slot,member
            if key not in tested:
                st,nodes,depth,mapping = compiled.search(window,np.array(member),slot,5000000)
                data = dict(right=member,status=("UNSAT","SAT","UNKNOWN")[st],
                            nodes=nodes,depth=depth)
                if st==1:
                    partial = mapping.tolist()
                    extras = iter(sorted(set(range(83))-set(partial)))
                    data["left"] = [next(extras) if x==-1 else x for x in partial]
                tested[key]=data
            result.append(tested[key])
        excluded = all(x["status"]=="UNSAT" for x in result)
        cases.append(dict(slot=slot,right=right,orbit=result,excluded=excluded))
        print(slot,right,len(result),[(x["status"],x["depth"]) for x in result],flush=True)
    paths = (source,old/"full.json",model,here/"PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (here/"result.json").write_text(json.dumps(dict(cases=cases,hashes=hashes),indent=2)+"\n")


if __name__ == "__main__":
    main()
