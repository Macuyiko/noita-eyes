"""Grow a physical W1 witness from the frozen bridge, one prefix at a time."""
from hashlib import sha256
import json
from pathlib import Path

import center
from run import HERE, ROOT, decode


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    path=HERE/"result.json"
    witness=json.loads(path.read_bytes())["results"]["all26"]
    pair=witness["best"][-1]
    hint=next(c["entry"] for c in witness["calls"] if (c["left"],c["right"])==tuple(pair))
    results={}
    w=rows["W1"]
    for start in (24,12,0):
        center.CENTER=40-start
        ties=[(40+i-start,70+i-start) for i in range(26)]
        record=center.exact(w[start:],ties,hint)
        if "center" in record:
            hint=record["center"]
            initial=record["initial"].copy()
            before=0
            for eye in reversed(w[:start]):
                h=(initial.index(eye)-41)%83
                if h>=41:
                    break
                initial=initial[8:]+initial[:8]
                j=(h+33)%83
                initial[h],initial[j]=initial[j],initial[h]
                before+=1
            record["frozen_left"]=before
            if before==start:
                record["frozen_common_reset"]={n:len(decode(initial,r,33,8,41))
                                               for n,r in rows.items()}
        results[start]=record
        print(start,record["status"],record.get("frozen_left"),
              record.get("frozen_common_reset"),flush=True)
        paths=(source,path,HERE/"STAGED_PLAN.md",HERE/"center.py",HERE/"run.py",Path(__file__))
        payload=dict(results=results,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                             for p in paths})
        (HERE/"staged_result.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
