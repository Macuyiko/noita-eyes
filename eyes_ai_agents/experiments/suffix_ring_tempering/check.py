import hashlib
import json
import math
import random
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def deleted_rank_score(words,ring):
    q = [0]*83
    for i,c in enumerate(ring):
        q[c] = i
    def jump(a,b,c):
        return (q[c]-q[a]-int(q[c]>q[b])+int(q[a]>q[b]))%82
    return sum((((jump(*w[:3])-jump(*w[3:])+41)%83)-41)**2 for w in words)


def canonical(ring):
    i = ring.index(0)
    r = ring[i:]+ring[:i]
    return min(r,r[:1]+r[:0:-1])


def main():
    r = read(HERE/"result.json")
    for name,digest in r["hashes"].items():
        assert sha(ROOT/name)==digest
    sources = read(HERE.parent/"suffix_ring_jump/sources.json")
    target = read(ROOT/"data/corpus.json")["full"]
    equations = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    physical = runpy.run_path(str(HERE.parent/"suffix_ring_policy_subsets/check.py"))["physical"]
    cases = []
    check_count = 0
    for i,(source,outcome) in enumerate(zip(sources+[dict(rows=target)],r["outcomes"],strict=True)):
        path = HERE/outcome["path"]
        assert outcome["sha256"]==sha(path)
        out = read(path)
        data = source["rows"]
        assert sum(map(len,data.values()))==1036
        words = [[c for n,t in e["cells"] for c in data[n][t-2:t+1]] for e in equations]
        assert words==out["words"]
        rng = random.Random(936000)
        rings = [rng.sample(range(83),83) for _ in range(16)]
        assert rings==out["start"]
        temps = [0.5*512**(i/15) for i in range(16)]
        assert temps==out["temps"]
        energy,best = min((deleted_rank_score(words,p),p) for p in rings)
        selection = random.Random(936200)
        total = accepted = 0
        for j,rounds in enumerate(out["rounds"]):
            values = []
            for p in rounds["output"]:
                assert len(p["ring"])==83 and sorted(p["ring"])==list(range(83))
                assert len(p["best"])==83 and sorted(p["best"])==list(range(83))
                current = deleted_rank_score(words,p["ring"])
                previous_best = deleted_rank_score(words,p["best"])
                check_count += 2
                assert current==p["energy"] and previous_best==p["best_energy"] and previous_best<=current
                if previous_best<energy:
                    energy,best = previous_best,p["best"]
                n,m,z,x,y = p["counts"]
                assert n<=8192 and m==z+x+y and m<=n
                if previous_best:
                    assert n==8192
                total += n
                accepted += m
                values.append(current)
            for k,swap in zip(range(j%2,15,2),rounds["exchanges"],strict=True):
                assert swap["pair"]==[k,k+1]
                ratio = (1/temps[k]-1/temps[k+1])*(values[k]-values[k+1])
                u = selection.random()
                expected = ratio>=0 or u<math.exp(ratio)
                assert (ratio,u,expected)==(swap["ratio"],swap["u"],swap["accept"])
                if expected:
                    values[k],values[k+1] = values[k+1],values[k]
        assert (energy,best)==(out["best_cost"],out["best"])
        if out["reason"]=="ROUND_CAP":
            assert len(out["rounds"])==256 and energy and total==16*256*8192
        elif out["reason"]=="ZERO":
            assert energy==0
        else:
            assert out["reason"]=="TIME_GUARD" and out["rounds"][-1]["elapsed"]>=120
        scores,support = physical(data,best,equations)
        key_matches = sum(a==b for a,b in zip(canonical(best),canonical(source["ring"]))) if i<2 else None
        cases.append(dict(energy=energy,aligned_ties=scores,input_support=support,exact_root=i<2 and key_matches==83,
                          nominal_key_positions=key_matches,proposals=total,accepted=accepted,
                          kernel_window_seconds=out["rounds"][-1]["elapsed"]))
    audit = dict(status="PASS",verified_scores=check_count,cases=cases,
                 result_sha256=sha(HERE/"result.json"),checker_sha256=sha(HERE/"check.py"))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2))
    print(audit)


if __name__=="__main__":
    main()
