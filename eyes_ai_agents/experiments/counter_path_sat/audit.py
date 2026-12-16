"""Check the coordinate reduction, live domains, and known physical keys."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from run import COORDINATE,CORPUS,D,HEADS,HERE,INVERSE,K,P,S,sha,tree


def replay(rows,root,words):
    nodes=tree(rows)
    certificates={}
    steps=0
    for row,inputs in zip(rows,words,strict=True):
        physical=root[:]
        stationary=[root[i] for i in COORDINATE]
        at=0
        for t,(eye,head) in enumerate(zip(row,inputs,strict=True)):
            phase=t%2
            shift=S if phase else 0
            h=INVERSE[(head-shift)%P]
            ds=1 if not phase else -1
            assert 0<=head<K and (HEADS[phase]>>h)&1
            assert stationary[h]==physical[head]==eye
            assert COORDINATE[h+ds]==(COORDINATE[h]+ds*D)%P
            for x,domain in nodes[at].domains.items():
                assert domain>>stationary.index(x)&1
            if at in certificates:
                assert certificates[at]==stationary
            certificates[at]=stationary[:]
            stationary[h],stationary[h+ds]=stationary[h+ds],stationary[h]
            neighbor=(head+ds*D)%P
            physical[head],physical[neighbor]=physical[neighbor],physical[head]
            physical=[physical[(i-ds*S)%P] for i in range(P)]
            at=nodes[at].out[eye]
            steps+=1
        for t,head in reversed(list(enumerate(inputs))):
            ds=1 if t%2==0 else -1
            physical=[physical[(i+ds*S)%P] for i in range(P)]
            passive=(head+ds*D)%P
            physical[head],physical[passive]=physical[passive],physical[head]
        assert physical==root
    return steps,len(nodes),sum(len(n.domains) for n in nodes)


def main():
    result=json.loads((HERE/"result.json").read_bytes())
    assert result["corpus_sha256"]==sha(CORPUS) and result["source_sha256"]==sha(HERE/"run.py")
    assert result["key"]==[D,S,K] and result["workers"]==16 and result["seconds"]==120
    assert sum(map(len,json.loads(CORPUS.read_bytes())["full"].values()))==1036
    assert not result["gate"] and not result["targets"]
    checked=0
    for phase,h in product((0,1),range(K)):
        s=S if phase else 0
        direction=-1 if phase else 1
        head=INVERSE[(h-s)%P]
        partner=INVERSE[(h-s+direction*D)%P]
        assert partner-head==direction and (HEADS[phase]>>head)&1
        checked+=1
    plants=[]
    for p in result["controls"]:
        physical,nodes,live=replay(p["rows"][:7],p["root"],p["inputs"][:7])
        assert p["known"]["root"]==p["root"] and p["known"]["train_decoded"]==p["inputs"][:7]
        assert p["known"]["status"]=="OPTIMAL"
        assert nodes==p["fit"]["nodes"]
        assert p["fit"]["status"]=="UNKNOWN" and p["fit"]["active"] and p["fit"]["branches"]>0
        logs=HERE/f"{p['seed']}.log"
        known=HERE/f"{p['seed']}_known.log"
        assert sha(logs)==p["fit"]["log_sha256"] and sha(known)==p["known"]["log_sha256"]
        text=logs.read_text(encoding="utf-8")
        assert "num_workers: 16" in text and "status: UNKNOWN" in text and "Starting search at" in text
        plants.append(dict(seed=p["seed"],replayed=physical,nodes=nodes,live_positions=live,
                           key_sha256=sha256(bytes(p["root"])).hexdigest(),branches=p["fit"]["branches"],
                           seconds=p["fit"]["seconds"]))
    out=dict(status="PASS",path_edges=checked,controls=plants,result_sha256=sha(HERE/"result.json"),
             audit_sha256=sha(Path(__file__)))
    (HERE/"audit.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(out,indent=2))


if __name__=="__main__":
    main()
