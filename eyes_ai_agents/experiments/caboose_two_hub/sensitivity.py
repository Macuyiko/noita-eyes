"""Remove the extra W1 head ties but retain both skipped reads."""
from functools import cache
from hashlib import sha256
import json
from pathlib import Path

from audit import check, classes
from cover import bank
from run import HERE, ROOT


def evaluate(eyes, gap):
    kept=[i for i in range(26) if i not in (gap,gap+1)]
    blocks=classes(eyes,kept)
    assert len(blocks)<=21
    labels={x:i for i,b in enumerate(blocks) for x in b}
    events=[(i,x,1<<labels[x]) for i,x in enumerate(eyes)]
    full=(1<<len(blocks))-1
    links=[(("W1",i),("W1",i+30)) for i in kept]
    # Necessary same-bank successor conditions. Reject masks
    # that would cause a consecutive identical emission.
    last={}
    rules=set()
    for i,x,bit in events:
        if x in last:
            between=0
            for _,_,b in events[last[x]+1:i]:
                between|=b
            rules.add((bit,between))
        last[x]=i
    valid={}
    union=0
    possible=0
    for mask in range(1,full+1):
        if any(mask&bit and not mask&between for bit,between in rules):
            continue
        possible+=1
        seq=[(i,x) for i,x,bit in events if mask&bit]
        count=bank({"W1":seq},links)
        # Independent symbolic audit of every mask surviving
        # the elementary adjacent-repeat screen.
        status=check(eyes,{x for i,x in seq},kept)
        assert (count is not None)==(status=="valid")
        if count is not None:
            valid[mask]=count
            union|=mask
    @cache
    def cover(mask):
        if mask==0:
            return ()
        bit=mask&-mask
        best=None
        for m in valid:
            if m&bit and m&mask==m and (r:=cover(mask^m)) is not None:
                if best is None or len(r)+1<len(best):
                    best=(m,*r)
        return best
    win=cover(full) if union==full else None
    return dict(classes=len(blocks),after_repeat_screen=possible,valid=len(valid),
                uncovered=[sorted(g) for i,g in enumerate(blocks) if not union>>i&1],
                minimum=None if win is None else len(win),
                witness=None if win is None else
                [dict(eyes=sorted(x for x,i in labels.items() if m>>i&1),slots=valid[m]) for m in win])


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    records={}
    for gap in (11,12):
        records[gap]=evaluate(rows["W1"][40:96],gap)
        print(gap,records[gap],flush=True)
    paths=(source,HERE/"SENSITIVITY_PLAN.md",HERE/"audit.py",HERE/"cover.py",
           HERE/"run.py",Path(__file__))
    payload=dict(records=records,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                         for p in paths})
    (HERE/"sensitivity_result.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
