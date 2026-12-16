"""Audit wider read windows as a separate hypothesis."""
from hashlib import sha256
import json
from pathlib import Path

from audit import step
from repair_audit import full_word

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def prefix(key,seq,k):
    deck=tuple(key)
    heads=[]
    for x in seq:
        h=deck.index(x)
        if h>=k:
            break
        heads.append(h)
        deck=step(deck,h)
    return heads


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    w=rows["W1"]
    candidates=[]
    files=[HERE/name for name in ("repair_result.json","restart_result.json","beam_result.json")]
    for p in files:
        entries=json.loads(p.read_bytes())["results"]["W1"]
        for index,r in enumerate(entries if isinstance(entries,list) else [entries]):
            if r["unequal"]:
                continue
            initial,word=full_word(r["center"],w)
            assert all(word[40+i]==word[70+i] for i in range(26))
            width,shift=min((1+max((h-j)%83 for h in word),j) for j in range(83))
            key=initial[shift:]+initial[:shift]
            assert prefix(key,w,width)==[(h-shift)%83 for h in word]
            candidates.append(dict(width=width,shift=shift,initial=key,file=p.name,index=index))
    best=min(candidates,key=lambda r:r["width"])
    width=best["width"]
    key=best["initial"]
    next_deck=step(tuple(key),key.index(w[0]))
    included={n:len(prefix(key,r,width)) for n,r in rows.items()}
    external={n:len(prefix(next_deck,r[1:],width)) for n,r in rows.items()}
    best.update(included=included,external=external)
    print("best width",width,"full W1",included["W1"],"all panels",included,external)
    paths=(source,HERE/"WIDTH_PLAN.md",Path(__file__),HERE/"audit.py",
           HERE/"repair_audit.py",*files)
    payload=dict(best=best,widths=[(r["file"],r["index"],r["width"]) for r in candidates],
                 hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/"width_result.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
