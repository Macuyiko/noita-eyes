from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from run import here,root,pattern,search,literal

source = root/"data/corpus.json"
old = root/"experiments/chaocipher_slot82_exact/result.json"
target = json.loads(source.read_bytes())["full"]["W1"]
synthetic = json.loads(old.read_bytes())["plant_row"]
cap = 30000000


def solve(row,fit):
    state,nodes,depth,reads = search(np.array(pattern(row[:fit])),cap)
    result = dict(status=("UNSAT","SAT","UNKNOWN")[state],nodes=nodes,depth=depth,
                  fit=fit)
    if state==1:
        reads = reads.tolist()
        result["reads"] = reads
        assert literal(reads)==pattern(row[:fit])
        left,right = list(range(83)),list(range(83))
        labels = {}
        for r,c in zip(reads,row):
            at = right.index(r)
            token = left[at]
            assert labels.setdefault(token,c)==c
            left = left[at:]+left[:at]
            left.insert(41,left.pop(1))
            right = right[at+1:]+right[:at+1]
            right.append(right.pop(2))
        extras = iter(sorted(set(range(83))-set(labels.values())))
        key = [labels[i] if i in labels else next(extras) for i in range(83)]
        result["key"] = key
        result["active"] = sorted(set(reads))
        left,right = key.copy(),list(range(83))
        matched = 0
        for c in row:
            at = left.index(c)
            if right[at] not in result["active"]:
                break
            matched+=1
            left = left[at:]+left[:at]
            left.insert(41,left.pop(1))
            right = right[at+1:]+right[:at+1]
            right.append(right.pop(2))
        assert matched>=fit
        result["flank"] = matched-fit
    print(result["status"],result["nodes"],result["depth"],result.get("flank"),flush=True)
    return result


results = {"plant":solve(synthetic,32)}
if results["plant"]["status"]=="SAT":
    results["interior"] = solve(target[20:],32)
    if results["interior"]["status"]=="SAT":
        results["full"] = solve(target[1:],len(target)-1)
paths = (source,old,here/"run.py",here/"EXTENSION_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"extension.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")
