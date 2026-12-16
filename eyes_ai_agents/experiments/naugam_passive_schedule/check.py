import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mechanics():
    maps = []
    for h in range(83):
        deck = list(range(83))
        j = (h+33) % 83
        deck[h],deck[j] = deck[j],deck[h]
        deck = deck[-8:] + deck[:-8]
        maps.append([deck.index(p) for p in range(83)])
    silent = [sorted({(maps[h][q], q==(h+33)%83) for h in range(41) if h!=q})
              for q in range(83)]
    return maps,silent


def literal_gap(left,right,masks,motors):
    maps,silent = motors
    current = {h:(0,0) for h in range(83) if masks[left] >> h & 1}
    for t in range(left,right):
        next_values = {}
        for q,(cost,times) in current.items():
            if t == left:
                if q >= (83 if left == 0 else 41):
                    continue
                moves = [(maps[q][q],False)]
            else:
                moves = silent[q]
            for dest,passive in moves:
                if masks[t+1] >> dest & 1:
                    best,union = next_values.get(dest,(10000,0))
                    next_values[dest] = (min(best,cost+passive),union | times | ((1<<t) if passive else 0))
        current = next_values
    minimum, union = 10000,0
    for q,(best,times) in current.items():
        if q<41:
            minimum = min(minimum,best)
            union |= times
    return minimum,[t for t in range(left+1,right) if union>>t&1]


def replay_source(source,p,maps):
    key = source["key"]
    positions = [key.index(c) for c in range(83)]
    passive = []
    for t,(c,h) in enumerate(zip(source["rows"][p],source["words"][p],strict=True)):
        assert h < (83 if t==0 else 41) and positions[c]==h
        passive.append(positions.index((h+33)%83))
        positions = [maps[h][q] for q in positions]
    return passive


def main():
    result = read(HERE/"result.json")
    for path,digest in result["hashes"].items():
        assert sha(ROOT/path)==digest
    old = read(HERE.parent/"naugam_layer_matching/result.json")
    sources = [read(ROOT/f"experiments/naugam_frequency_tempering/source{i}.json") for i in range(2)]
    corpus = read(ROOT/"data/corpus.json")
    datasets = [s["rows"] for s in sources]+[[corpus["full"][n] for n in corpus["names"]]]
    motors = mechanics()
    summaries = []
    for i,(rows,case,previous) in enumerate(zip(datasets,result["cases"],old["outcomes"],strict=True)):
        assert sum(map(len,rows))==1036
        counts = dict(gaps=0,demand=0,forced_steps=0,alternate_checks=0)
        for p,(row,out,domains) in enumerate(zip(rows,case["panels"],previous["domains"],strict=True)):
            assert out["status"]=="FEASIBLE_RELAXATION"
            passive = replay_source(sources[i],p,motors[0]) if i<2 else None
            wanted = []
            for code in set(row):
                ids = [t for t,x in enumerate(row) if x==code]
                wanted.extend((b,a,code) for a,b in zip(ids,ids[1:]))
            tasks = []
            for val,(right,left,code) in zip(out["gaps"],sorted(wanted),strict=True):
                assert val["card"]==code and val["gap"]==[left,right]
                cost,times = literal_gap(left,right,[v[code] for v in domains],motors)
                assert [cost,times]==[val["minimum"],val["eligible"]]
                if passive is not None:
                    used = [t for t in range(left+1,right) if passive[t]==code]
                    assert used==val["planted_passive"] and len(used)>=cost and set(used)<=set(times)
                tasks.extend([times]*cost)
                counts["gaps"] += 1
            counts["demand"] += len(tasks)
            assert len(tasks)==out["demand"]
            assigned = [None]*len(tasks)
            for job,t in out["assignment"]:
                assert assigned[job] is None and t in tasks[job]
                assigned[job] = t
            assert None not in assigned and len(set(assigned))==len(tasks)
            forced = []
            for t in assigned:
                if not any(t not in word and len(set(word))==len(tasks) for word in itertools.product(*tasks)):
                    forced.append(t)
                counts["alternate_checks"] += 1
            assert sorted(forced)==out["forced_steps"]
            counts["forced_steps"] += len(forced)
        summaries.append(counts)
    audit = dict(status="PASS",summaries=summaries,result_sha256=sha(HERE/"result.json"),checker_sha256=sha(HERE/"check.py"))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2))
    print(audit)


if __name__=="__main__":
    main()
