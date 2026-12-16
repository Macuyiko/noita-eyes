import hashlib
import json
import random
import runpy
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent/"landing_skip_count_controls"
GEOMETRY = HERE.parent/"landing_skip_translation_states/result.json"
source = runpy.run_path(str(PRIOR/"run.py"))


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def signature(word):
    prior = {}
    return tuple(prior.setdefault(x,i) for i,x in enumerate(word))


def cross(word):
    a,b = Counter(word[::2]),Counter(word[1::2])
    return sum(n*b[x] for x,n in a.items())


def measure(rows, windows, rank=None, plaintext=None):
    result = []
    for w in windows:
        p,a,b = w[0]
        q,c,d = w[1]
        left,right = rows[p][a:b],rows[q][c:d]
        exact = signature(left)==signature(right)
        paired = cross(left) if exact else 0
        parity = 0
        if rank:
            offsets = [(rank[y]-rank[x])%83 for x,y in zip(left,right,strict=True)]
            parity = 2 if len(set(offsets))==1 else 1 if (
                len(set(offsets[::2]))==1 and len(set(offsets[1::2]))==1) else 0
            if parity==2:
                assert exact
            for i in range(2,len(left)):
                u = plaintext[p][a+i-3]
                assert u==plaintext[q][c+i-3]
                earlier = (rank[left[i-2]]+u)%83==rank[left[i-1]]
                partner = (rank[right[i-2]]+u)%83==rank[right[i-1]]
                assert (offsets[i]-offsets[i-2])%83==u*(int(partner)-int(earlier))%83
        result.append([int(exact),len(left)-len(set(left)),len(right)-len(set(right)),
            len(left[::2])-len(set(left[::2])),len(left[1::2])-len(set(left[1::2])),paired,parity])
    return result


def summaries(trials,observed):
    n = len(observed)
    per = [Counter() for _ in range(n)]
    joint = Counter()
    for skip,values in trials:
        iso = []
        rich = []
        for i,(r,w) in enumerate(zip(values,observed,strict=True)):
            exact,repeats,_,_,_,crossed,shift = r
            enough = bool(exact and repeats>=w[1])
            iso.append(bool(exact))
            rich.append(enough)
            if exact:
                per[i]["iso"] += 1
            if enough:
                per[i]["rich"] += 1
                per[i]["rich_with_ge7"] += skip>=7
                per[i]["rich_with_cross"] += crossed>=w[5]
                per[i]["rich_changing_parity"] += shift==0
            per[i]["translation"] += shift==2
            per[i]["separate_parity"] += shift==1
        complete_rich = all(rich)
        joint["iso"] += all(iso)
        joint["rich"] += complete_rich
        joint["rich_with_ge7"] += complete_rich and skip>=7
        joint["ge7"] += skip>=7
        joint["rich_with_cross"] += complete_rich and all(r[5]>=w[5] for r,w in zip(values,observed,strict=True))
        joint["rich_with_ge7_at_most_one_translation"] += (
            complete_rich and skip>=7 and sum(r[6]==2 for r in values)<=1)
    return dict(windows=[dict(p) for p in per],joint=dict(joint))


def main():
    outfile = HERE/"result.json"
    assert not outfile.exists()
    corpus = source["CORPUS"]
    rows = read(corpus)["full"]
    ties = read(source["TIES"])["retained"]
    books = read(source["BOOKS"])["books"]
    windows = [w["cells"] for w in read(GEOMETRY)["cases"][-1]["windows"]]
    tree = source["geometry"](rows,ties)
    frozen = read(PRIOR/"result.json")
    assert sum(map(len,rows.values()))==1036
    obs = measure(rows,windows)
    assert all(w[0]==1 and w[1]==w[2] for w in obs)
    profiles = []
    for i,profile in enumerate(frozen["profiles"]):
        rng = random.Random(profile["generator_seed"])
        records = []
        for old in profile["records"]:
            fresh,dataset = source["sample"](rows,tree,books,i,rng.getrandbits(64),True)
            assert fresh==old and sum(map(len,dataset["rows"].values()))==1036
            ranks = {c:r for r,c in enumerate(dataset["ring"])}
            data = measure(dataset["rows"],windows,ranks,dataset["inputs"])
            records.append([fresh[0],data])
        counts = summaries(records,obs)
        print(i,counts,flush=True)
        profiles.append(dict(records=records,counts=counts))
    deps = [corpus,source["TIES"],source["BOOKS"],PRIOR/"result.json",PRIOR/"audit.json",PRIOR/"run.py",
            GEOMETRY,HERE/"PLAN.md",Path(__file__).resolve()]
    out = dict(windows=windows,observed=obs,fields=["exact","left_repeated","right_repeated",
        "left_even_repeated","left_odd_repeated","cross_parity_pairs_when_exact","rank_relation"],
        profiles=profiles,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in deps})
    outfile.write_text(json.dumps(out,separators=(",",":"))+"\n",encoding="ascii")
    print("observed",obs,flush=True)


if __name__=="__main__":
    main()
