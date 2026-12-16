import hashlib
import json
import math
import random
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
driver = runpy.run_path(str(HERE/"run.py"))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def replay(words, ring, book):
    assert sorted(ring)==list(range(83)) and ring[:2]==[17,36]
    rank = [ring.index(x) for x in range(83)]
    code = []
    bad = 0
    for x,y,z in words:
        a,b,c = rank[x],rank[y],rank[z]
        # Reverse prediction with the two possible predecessors in the
        # restricted translation. The reverse candidate is determined
        # by either the whole chord or the second half of the chord.
        normal = (c-a)%83
        half = (c-b)%83
        jumps = []
        if normal in book:
            jumps.append(normal)
        if half in book and (b-half)%83==a:
            jumps.append(half)
        assert len(jumps)<=1
        if jumps:
            u = jumps[0]
            next_ = (a+u)%83
            if next_==b:
                next_ = (next_+u)%83
            assert next_==c
            code.append(u)
        else:
            bad += 1
    return bad,code


def main():
    result_path = HERE/"result.json"
    result = read(result_path)
    for rel,digest in result["hashes"].items():
        assert sha((ROOT/rel).read_bytes())==digest
    raw = read(driver["CORPUS"])["full"]
    sources = read(driver["SOURCES"])
    assert [sha(bytes(s["ring"])) for s in sources]==result["key_hashes"]
    assert sum(map(len,raw.values()))==1036
    cases = []
    temps = driver["TEMPS"]
    for i,entry in enumerate(result["cases"]):
        path = HERE/entry["path"]
        assert sha(path.read_bytes())==entry["sha256"]
        case = read(path)
        source = sources[i%2]
        assert all(len(source["rows"][p])==len(row) and source["rows"][p][:3]==row[:3]
                   for p,row in raw.items())
        words = [word for row in source["rows"].values() for word in zip(row[1:],row[2:],row[3:])]
        book = {0,*source["book"]}
        original = source["ring"]
        assert case["initial"]==driver["starts"](i,original,i>=2)
        if i>=2:
            assert all(sum(a!=b for a,b in zip(ring,original,strict=True))==24 for ring in case["initial"])
        best_cost,best_ring = min((replay(words,r,book)[0],r) for r in case["initial"])
        assert best_cost==case["initial_best"]
        exchange = random.Random(944200+10000*i)
        proposals = accepted = checked = 0
        for t,round_ in enumerate(case["rounds"]):
            assert len(round_["endpoints"])==16 and len(round_["swaps"])==len(range(t%2,15,2))
            scores = []
            for ring,seed,score,best,low,(moves,accepts) in round_["endpoints"]:
                assert 0<=accepts<=moves<=8192 and seed>0
                assert moves==8192 or low==0
                assert replay(words,ring,book)[0]==score
                assert replay(words,best,book)[0]==low
                assert low<=score
                if low<best_cost:
                    best_cost,best_ring = low,best
                proposals += moves
                accepted += accepts
                checked += 2
                scores.append(score)
            for left,exchange_record in zip(range(t%2,15,2),round_["swaps"],strict=True):
                a,b,ratio,u,decision = exchange_record
                assert (a,b)==(left,left+1)
                correct = (1/temps[a]-1/temps[b])*(scores[a]-scores[b])
                assert correct==ratio and exchange.random()==u
                assert decision==(ratio>=0 or u<math.exp(ratio))
        state = case["state"]
        assert state==entry["state"]
        if state=="ROUND_CAP":
            assert proposals==16*8192*128 and len(case["rounds"])==128 and best_cost>0
        elif state=="ZERO":
            assert best_cost==0
        else:
            assert state=="TIME_GUARD" and case["rounds"][-1]["elapsed"]>=180
        assert best_cost==case["best_score"]==entry["best_score"] and best_ring==case["best"]
        bad,decoded = replay(words,best_ring,book)
        assert bad==best_cost
        agreement = sum(a==b for a,b in zip(best_ring,original,strict=True))
        assert agreement==entry["agreement"]
        if agreement==83:
            split = {}
            at = 0
            for panel,row in source["rows"].items():
                end = at+len(row)-3
                split[panel] = decoded[at:end]
                at = end
            assert at==1009 and sha(json.dumps(split).encode())==source["inputs_sha256"]
        cases.append(dict(state=state,initial_best=case["initial_best"],best=best_cost,
                          agreement=agreement, rounds=len(case["rounds"]), proposals=proposals,
                          accepted=accepted,checked_endpoints=checked,wall=case["rounds"][-1]["elapsed"]))
    assert len(cases)==(2 if all(c["state"]=="ZERO" for c in cases[:2]) else 4)
    evidence = dict(status="PASS",cases=cases,result_sha256=sha(result_path.read_bytes()),
                    checker_sha256=sha(Path(__file__).read_bytes()))
    (HERE/"audit.json").write_text(json.dumps(evidence,indent=2)+"\n",encoding="ascii")
    print(evidence)


if __name__=="__main__":
    main()
