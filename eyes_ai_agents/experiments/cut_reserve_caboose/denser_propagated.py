from hashlib import sha256
import json
from pathlib import Path

import denser
from denser import HERE, ROOT, K, WIDTHS, placements, plant, options, groups, forward


def trimmed_choices(rows,bits,ties):
    choices = [options(row,b) for row,b in zip(rows,bits)]
    assert all(choices)
    masks = [choice[0] for choice in choices]
    positions = [choice[1] for choice in choices]
    candidates = [
        {eye:{slot:tuple(pos[t][slot] for t in range(len(row)) if row[t]==eye)
              for slot in range(83) if mask>>slot&1}
         for eye,mask in per_eye.items()}
        for row,per_eye,pos in zip(rows,masks,positions)]
    visits = [{eye:[i for i,x in enumerate(row) if x==eye] for eye in c}
              for row,c in zip(rows,candidates)]
    for p,c in enumerate(candidates):
        for eye,entries in c.items():
            for slot,heads in list(entries.items()):
                required = {}
                for t,h in zip(visits[p][eye],heads):
                    b = bits[p]>>t&1
                    if required.setdefault(h,b)!=b:
                        del entries[slot]
                        break
            if not entries:
                return None
    while True:
        changed = False
        for group in ties:
            tied = [(p,rows[p][t],visits[p][rows[p][t]].index(t)) for p,t in group]
            common = set.intersection(*[
                {heads[j] for heads in candidates[p][eye].values()} for p,eye,j in tied])
            if not common:
                return None
            for p,eye,j in tied:
                entries = candidates[p][eye]
                for slot,heads in list(entries.items()):
                    if heads[j] not in common:
                        del entries[slot]
                        changed = True
                if not entries:
                    return None
        for p,c in enumerate(candidates):
            forced = [next(iter(entries)) for entries in c.values() if len(entries)==1]
            if len(forced)!=len(set(forced)):
                return None
            for entries in c.values():
                if len(entries)>1:
                    for slot in forced:
                        if slot in entries:
                            del entries[slot]
                            changed = True
                if not entries:
                    return None
        if not changed:
            return [(dict((eye,sum(1<<slot for slot in entries)) for eye,entries in c.items()),pos)
                    for c,pos in zip(candidates,positions)]


base_exact = denser.exact


def reduced(rows,bits,ties,choices):
    refined = trimmed_choices(rows,bits,ties)
    return None if refined is None else base_exact(rows,bits,ties,refined)


if __name__=="__main__":
    denser.exact = reduced
    source = ROOT/"data/corpus.json"
    windows = HERE/"rotation_result.json"
    raw = json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    tails = [tuple(raw["W1"][40:]),tuple(raw["E2"][45:])]
    rows = [r[:n+2] for r,n in zip(tails,WIDTHS)]
    interval = json.loads(windows.read_bytes())["local"]
    paths = (source,windows,HERE/"sparse.py",HERE/"DENSE_PLAN.md",HERE/"denser.py",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    results = {}
    for gap in (11,12):
        digest = plant(gap)
        case = denser.scan(rows,gap,interval)
        for win in case["wins"]:
            resets,classes = win["key"]
            win["frozen_lengths"] = [forward(row,key,classes) for row,key in zip(tails,resets)]
        results[gap] = dict(plant_hash=digest,case=case)
        print(gap,case["counts"],flush=True)
        (HERE/"dense_propagated_result.json").write_text(json.dumps(dict(results=results,hashes=hashes),
                                                                   indent=2)+"\n")
