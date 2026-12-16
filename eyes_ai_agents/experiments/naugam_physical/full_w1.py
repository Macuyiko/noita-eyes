"""Exact full-W1 continuation of the bridge policies."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from audit import turn
from run import HERE, ROOT, PARAM, solve


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    mode=sys.argv[1]
    skip=[] if mode=="all26" else [int(mode[-2:]),int(mode[-2:])+1]
    ties=[(("W1",40+i),("W1",70+i)) for i in range(26) if i not in skip]
    w=rows["W1"]
    result=solve({"W1":w},ties,PARAM,60)
    if "deck" in result:
        deck=result["deck"].copy()
        word=result["words"]["W1"]
        for eye,head in zip(w,word,strict=True):
            deck,actual=turn(deck,head)
            assert actual==eye
        assert all(word[a]==word[b] for (_,a),(_,b) in ties)
    paths=(source,HERE/"W1_PLAN.md",HERE/"run.py",HERE/"audit.py",Path(__file__))
    result["hashes"]={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    result.update(parameters=PARAM,scope=["W1",0,len(w)],ties=ties)
    (HERE/("full_"+mode+".json")).write_text(json.dumps(result,indent=2)+"\n")
    print(mode,result["status"],result.get("seconds"),flush=True)


if __name__=="__main__":
    main()
