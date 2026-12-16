"""Check relative position arithmetic and replay known physical assignments."""

from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent/"arbitrary_rewrite_tape/result.json"
CORPUS = ROOT/"data/corpus.json"
P = 83


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def options(gap):
    if gap%2==0:
        return (gap//2,)
    if gap>=P:
        return ((gap-P)//2,(gap+P)//2)
    return ()


def verify_arithmetic():
    tests=0
    for gap in range(1,2*P):
        for right_count in range(gap+1):
            legal = (2*right_count-gap)%P==0
            assert legal==(right_count in options(gap))
            tests+=1
    return tests


def replay_known(plant):
    update=plant["update"]
    example_comparisons=last_visits=0
    for row,moves,initial in zip(plant["rows"][:7],plant["moves"][:7],plant["tapes"][:7]):
        root=initial[:]
        position=0
        assert root[position]==row[0] and moves[0]==1
        positions=[0]
        right=[0]
        for i,d in enumerate(moves,1):
            assert root[(position+d)%P]==row[i]!=root[(position-d)%P]
            if i>1:
                assert (moves[i-2]!=d)==(update[row[i-2]]==row[i])
            root[position]=update[root[position]]
            position=(position+d)%P
            positions.append(position)
            right.append(right[-1]+(d==1))
            nearest=None
            for j in range(i):
                gap=i-j
                same=positions[j]==positions[i]
                assert same==(right[i]-right[j] in options(gap))
                if options(gap):
                    example_comparisons+=1
                if same:
                    nearest=j
            if nearest is not None:
                assert update[row[nearest]]==row[i]
                last_visits+=1
        inverse={x:i for i,x in enumerate(update)}
        for d in moves[::-1]:
            position=(position-d)%P
            root[position]=inverse[root[position]]
        assert position==0 and root==initial
    return example_comparisons,last_visits


def main():
    report=json.loads((HERE/"result.json").read_bytes())
    pinned=json.loads(PRIOR.read_bytes())
    assert report["corpus_sha256"]==pinned["corpus_sha256"]==sha(CORPUS)
    assert report["prior_sha256"]==sha(PRIOR)
    assert report["source_sha256"]==sha(HERE/"run.py")
    assert report["workers"]==16 and report["seconds"]==120
    assert not report["gate"] and report["target"]=={}
    assert sum(map(len,json.loads(CORPUS.read_bytes())["full"].values()))==1036
    controls=[]
    for plant,test in zip(pinned["plants"],report["controls"],strict=True):
        assert plant["seed"]==test["seed"] and test["preflight"]["status"]=="OPTIMAL"
        checked,visits=replay_known(plant)
        recorded=test["blind"]
        assert checked==recorded["metrics"]["comparisons"]
        path=HERE/f"{test['seed']}.log"
        assert recorded["log_sha256"]==sha(path)
        logs=path.read_text(encoding="utf-8")
        assert "num_workers: 16" in logs and "Starting search at" in logs
        assert len(recorded["runs"])==1
        trial=recorded["runs"][0]
        assert trial["status"]=="UNKNOWN" and trial["active"] and trial["branches"]>0
        assert "status: UNKNOWN" in logs and not test["reserve_exact"]
        controls.append(dict(seed=plant["seed"],checked_comparisons=checked,last_visits=visits,
                             branches=trial["branches"],seconds=trial["seconds"],
                             key_sha256=sha256(bytes(plant["update"])).hexdigest()))
    receipt=dict(status="PASS",controls=controls,arithmetic_cases=verify_arithmetic(),
                 result_sha256=sha(HERE/"result.json"),audit_sha256=sha(Path(__file__)))
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(receipt,indent=2))


if __name__=="__main__":
    main()
