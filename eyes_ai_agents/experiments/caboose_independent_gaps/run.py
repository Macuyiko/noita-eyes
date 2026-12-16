from collections import Counter,defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ANCHORS = (("E1",40),("E1",68),("W1",40),("W1",70),("E2",45),("E2",80))
MENU = ((0,0),*product(range(9,21),range(1,4)))
WIDTH = 24


def pattern(row):
    first = {}
    return tuple(first.setdefault(eye,i) for i,eye in enumerate(row))


def variants(row,start):
    return {gap:row[start:start+gap[0]]+row[start+gap[0]+gap[1]:start+WIDTH+gap[1]]
            for gap in MENU}


def inventory(rows,copies):
    out = []
    for panel,start in copies:
        signatures = defaultdict(list)
        for gap,row in variants(rows[panel],start).items():
            if len(row)!=WIDTH:
                continue
            sig = pattern(row)
            for n in range(9,WIDTH+1):
                signatures[sig[:n]].append(gap)
        out.append(signatures)
    return out


def score(signature):
    return sum(i!=x for i,x in enumerate(signature) if i>=9),len(signature)


def scan(views):
    common = set.intersection(*(set(v) for v in views))
    best = max(map(score,common))
    winners = []
    for signature in sorted(s for s in common if score(s)==best):
        options = [v[signature] for v in views]
        cost = sum(min(b for _,b in menu) for menu in options)
        repeats = [(i,j) for j,x in enumerate(signature) for i in range(j) if signature[i]==x]
        winners.append(dict(signature=signature,gaps=options,
                            minimum_deleted=cost,repeats=repeats))
    return dict(score=best,winners=winners)


def frozen_join(four,entry):
    signatures = [w["signature"] for w in four["winners"]]
    choices = [(score(s[:n]),s[:n],entry[s[:n]]) for s in signatures
               for n in range(9,len(s)+1) if s[:n] in entry]
    best = max(x[0] for x in choices)
    return dict(score=best,matches=[dict(signature=s,gaps=g) for value,s,g in choices if value==best])


def fixture():
    message = [0,1,2,3,4,1,5,2,4,6,1,7,4,0,6,2,7,3,8,0,9,4,3,7]
    rows = {}
    copies = []
    expected = ((9,1),(12,2),(15,3),(0,0))
    for i,(at,width) in enumerate(expected):
        row = [(13*x+7*i)%79 for x in message]
        if width:
            row[at:at] = list(range(80,80+width))
        row.extend([79,78,77])
        name = f"P{i}"
        copies.append((name,0))
        rows[name] = row
    result = scan(inventory(rows,copies))
    assert result["score"]==score(pattern(message))
    assert any(all(g in opts for g,opts in zip(expected,w["gaps"]))
               for w in result["winners"])
    return sha256(bytes(sum(rows.values(),[]))).hexdigest()


if __name__=="__main__":
    planted = fixture()
    source = ROOT/"data/corpus.json"
    controls = ROOT/"experiments/caboose_conditioned/controls.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    indexed = inventory(rows,ANCHORS)
    scopes = {"four":indexed[2:],"six":indexed}
    actual = {name:scan(views) for name,views in scopes.items()}
    for index,entry in enumerate(indexed[:2]):
        actual[f"E1_copy{index+1}"] = scan(indexed[2:]+[entry])
    frozen = {f"E1_copy{i+1}":frozen_join(actual["four"],entry)
              for i,entry in enumerate(indexed[:2])}
    disputed = {d:sorted({tuple(pair) for w in actual["four"]["winners"] for pair in w["repeats"]
                         if d in pair}) for d in (4,6,16,21)}
    for name,result in actual.items():
        print(name,result["score"],[(w["minimum_deleted"],[len(g) for g in w["gaps"]])
                                   for w in result["winners"]],flush=True)
    summary = {}
    for row in json.loads(controls.read_bytes()):
        view = inventory(row["full"],ANCHORS)
        summary[row["seed"]] = {name:scan(views)["score"]
                                for name,views in (("four",view[2:]),("six",view),
                                                   ("E1_copy1",view[2:]+view[:1]),
                                                   ("E1_copy2",view[2:]+view[1:2]))}
    assert len(summary)==128
    ranks = {name:sum(score[name]>=a["score"] for score in summary.values())
             for name,a in actual.items()}
    counts = {name:{str(k):v for k,v in Counter(
        record[name] for record in summary.values()).items()} for name in actual}
    print("At least actual",ranks,flush=True)
    print("Frozen E1 joins",{name:c["score"] for name,c in frozen.items()},"disputed repeats",disputed)
    paths = (source,controls,HERE/"PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"result.json").write_text(json.dumps(dict(actual=actual,control_scores=summary,
        frozen_E1=frozen,disputed_repeats=disputed,
        at_least=ranks,histograms=counts,plant_hash=planted,hashes=hashes),indent=2)+"\n")
