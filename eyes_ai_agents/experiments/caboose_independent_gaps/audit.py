from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
record = json.loads((here/"result.json").read_bytes())
for path,digest in record["hashes"].items():
    assert sha256((root/path).read_bytes()).hexdigest()==digest
raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
controls = json.loads((root/"experiments/caboose_conditioned/controls.json").read_bytes())
anchors = [("E1",40),("E1",68),("W1",40),("W1",70),("E2",45),("E2",80)]
scopes = dict(four=(2,3,4,5),six=(0,1,2,3,4,5),
              E1_copy1=(2,3,4,5,0),E1_copy2=(2,3,4,5,1))


def pair_views(rows):
    result = []
    for name,start in anchors:
        raw = rows[name]
        views = {}
        for at in range(9,21):
            for width in range(4):
                if width==0 and at!=9:
                    continue
                gap = (at,width) if width else (0,0)
                indices = [start+j+(width if j>=at else 0) for j in range(24)]
                if indices[-1]>=len(raw):
                    continue
                pair = [(i,j) for i,j in combinations(range(24),2)
                        if raw[indices[i]]==raw[indices[j]]]
                for n in range(9,25):
                    signature = (n,tuple((i,j) for i,j in pair if j<n))
                    views.setdefault(signature,set()).add(gap)
        result.append(views)
    return result


def examine(rows,actual=None):
    views = pair_views(rows)
    scores = {}
    for name,scope in scopes.items():
        common = set.intersection(*(set(views[i]) for i in scope))
        best = max((len({j for _,j in pairs if j>=9}),n) for n,pairs in common)
        scores[name] = list(best)
        if actual is not None:
            assert actual[name]["score"]==list(best)
            for w in actual[name]["winners"]:
                key = (len(w["signature"]),tuple(sorted(map(tuple,w["repeats"]))))
                assert key in common
                assert all(set(map(tuple,gaps))==views[i][key] for gaps,i in zip(w["gaps"],scope))
    return scores


observed = examine(raw,record["actual"])
for row in controls:
    assert examine(row["full"])==record["control_scores"][str(row["seed"])]
for d,expected in ((4,[[4,8]]),(6,[]),(16,[]),(21,[])):
    assert record["disputed_repeats"][str(d)]==expected
print("PASS: independent equality-pair scores for the corpus and all 128 controls")
