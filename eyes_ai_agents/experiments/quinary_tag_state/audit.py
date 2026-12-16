"""Audit the reachable-state quotient and replay every finalist literally."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re

from run import ALPHABET,CORPUS,HERE,MATRICES,PROSE,quotient,sha


def decode(row,key):
    axis,matrix,tag,drift=key
    a,b,c,d=MATRICES[matrix]
    v=divmod(tag,5)
    bias=divmod(drift,5)
    s,t=0,0
    decoded=[]
    inv=pow((a*d-b*c)%5,-1,5)
    for eye in row:
        lead,rem=divmod(eye,25)
        digit=[lead,*divmod(rem,5)]
        u=digit.pop(axis)
        decoded.append(5*((digit[0]-s)%5)+(digit[1]-t)%5)
        pair=((a*s+b*t+v[0]*u+bias[0])%5,(c*s+d*t+v[1]*u+bias[1])%5)
        x=(pair[0]-v[0]*u-bias[0])%5
        y=(pair[1]-v[1]*u-bias[1])%5
        assert (inv*(d*x-b*y)%5,inv*(-c*x+a*y)%5)==(s,t)
        s,t=pair
    return decoded


def collect(rows,key):
    count=[Counter(),Counter(),Counter()]
    observed=set()
    for i,raw in enumerate(rows):
        layer=0 if i<5 else 1 if i<7 else 2
        plain=decode(raw,key)
        ciphertext=()
        for k,r in enumerate(raw):
            ciphertext+=r,
            if k and ciphertext not in observed:
                count[layer][plain[k-1],plain[k]]+=1
            observed.add(ciphertext)
    first,select,reserve=count
    return [sum(v*(v-1)//2 for v in first.values()),
            sum(first[p]*n for p,n in select.items()),
            sum(first[p]*n for p,n in reserve.items())],list(map(lambda x:sum(x.values()),count))


def scope(rows,case):
    for finalist in case["finalists"]:
        values,edges=collect(rows,finalist["key"])
        assert values==[finalist[k] for k in ("training","validation","reserve")] and edges==finalist["edges"]
    ordered=sorted(case["finalists"],key=lambda x:(-x["validation"],-x["training"],x["key"]))
    assert ordered==case["finalists"] and len(ordered)==32
    assert len({tuple(x["key"]) for x in ordered})==32


def compare(k1,k2):
    assert k1[0]==k2[0] and k1[2:]==k2[2:]
    v=divmod(k1[2],5)
    bias=divmod(k1[3],5)
    source=[(0,0)]
    seen={(0,0)}
    while source:
        x,y=source.pop()
        for tag in range(5):
            values=[]
            for _,m,_,_ in (k1,k2):
                a,b,c,d=MATRICES[m]
                values.append(((a*x+b*y+tag*v[0]+bias[0])%5,
                               (c*x+d*y+tag*v[1]+bias[1])%5))
            assert values[0]==values[1]
            if values[0] not in seen:
                seen.add(values[0])
                source.append(values[0])
    return len(seen)


def main():
    report=json.loads((HERE/"result.json").read_bytes())
    original=json.loads((HERE/"literal_gate.json").read_bytes())
    files=dict(corpus=CORPUS,prose=PROSE,source=HERE/"run.py",rank=HERE/"rank.cpp",binary=HERE/"rank",literal_gate=HERE/"literal_gate.json")
    assert all(sha(path)==report[f"{name}_sha256"] for name,path in files.items())
    assert original["source_sha256"]==sha(HERE/"literal_run.py")
    assert original["rank_sha256"]==sha(HERE/"literal_rank.cpp")
    assert not original["gate"] and not original["scores"]
    assert all(p["recovery"] for p in report["plants"]) and not original["plants"][1]["recovery"]
    # Of 625 initial vector pairs, 480 span the plane and 144 span a line.
    # For each line, 80 matrices keep it invariant, giving four distinct
    # nonzero multipliers there. The remaining 400 must act on the plane.
    masks,_=quotient()
    classes=480*480+144*(400+4)+1
    assert classes==report["clipped"]==sum(mask.count("1") for mask in masks)
    assert compare(report["plants"][1]["key"],report["plants"][1]["canonical"])==5
    raw=list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,raw))==1036 and report["gate"]
    prose=re.sub("[^a-z]+","",PROSE.read_text(encoding="utf-8").lower()).replace("j","i")
    plants={}
    for p in report["plants"]:
        pieces=[row[p["cut"]:] for row in p["rows"]]
        scope(pieces,p["fit"])
        win=p["fit"]["finalists"][0]
        assert win["key"]==p["canonical"] and win["validation"]>p["fit"]["finalists"][1]["validation"]
        assert [decode(row,win["key"]) for row in pieces]==p["expected"]
        assert sorted(p["chart"])==sorted(ALPHABET)
        inverse={v:x for x,v in p["chart"].items()}
        for row,start in zip(p["expected"],p["anchors"],strict=True):
            assert "".join(inverse[x] for x in row)==prose[start:start+len(row)]
        plants[p["seed"]]=dict(reserved_codes=sum(len(r) for r in p["expected"][-2:]),
                               reserve=win["reserve"],key_sha256=key_hash(win["key"]))
    wins={}
    for tag,f in report["scores"].items():
        name,s=tag.split("_")
        cut=int(s)
        labels=list(range(83)) if name=="eyes" else report["labels"][name]
        assert sorted(labels)==list(range(83))
        scope([[labels[x] for x in row[cut:]] for row in raw],f)
        win=f["finalists"][0]
        wins[tag]=dict(reserve=win["reserve"],tag_coefficient=win["key"][2],key_sha256=key_hash(win["key"]))
    assert len(wins)==8
    for cut in (0,1):
        head=wins[f"eyes_{cut}"]
        assert head["tag_coefficient"]==0
        assert head["reserve"]<=max(wins[f"{name}_{cut}"]["reserve"] for name in report["labels"])
    summary=dict(status="PASS",filter_classes_per_scope=classes*3,reviewed_finalists=320,
                 plants=plants,wins=wins,result_sha256=sha(HERE/"result.json"),
                 audit_sha256=sha(Path(__file__)))
    (HERE/"audit.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2))


def key_hash(key):
    axis,m,v,c=key
    return sha256(bytes([axis,*MATRICES[m],v,c])).hexdigest()


if __name__=="__main__":
    main()
