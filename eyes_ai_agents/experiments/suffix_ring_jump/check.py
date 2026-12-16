import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def orbit(ring, omitted, start, direction):
    n = len(ring)
    index = ring.index(start)
    return [ring[(index + direction*t) % n] for t in range(n) if ring[(index+direction*t)%n]!=omitted]


def decode(rows, ring):
    assert sorted(ring)==list(range(83))
    decoded = {}
    for name,row in rows.items():
        for t in range(3,len(row)):
            a,b,c = row[t-2:t+1]
            order = orbit(ring,b,a,1)
            assert len(order)==82 and order[0]==a and c!=b
            u = order.index(c)
            assert orbit(ring,b,c,-1)[u] == a
            decoded[name,t] = u
    assert len(decoded) == 1009
    return decoded


def score(words, windows):
    return [sum(words[x,a+t] == words[y,b+t] for t in range(1,n)) for x,a,y,b,n in windows]


def main():
    result = read(HERE/"result.json")
    for name,digest in result["hashes"].items():
        assert sha(ROOT/name)==digest
    sources = read(HERE/"sources.json")
    rows = read(ROOT/"data/corpus.json")["full"]
    assert result["windows"] == [["E2",39,"E2",74,32],["E4",57,"E5",58,33],["E4",68,"W4",71,34]]
    expected = [31,32,33]
    for seed,key_hash,source in zip(range(927000,927002),result["source_key_hashes"],sources,strict=True):
        assert source["seed"]==seed
        assert key_hash==hashlib.sha256(bytes(source["ring"])).hexdigest()
        assert {n:len(r) for n,r in source["rows"].items()}=={n:len(r) for n,r in rows.items()}
        assert all(source["rows"][n][:3]==r[:3] for n,r in rows.items())
        assert score(decode(source["rows"],source["ring"]),result["windows"])==expected
    notes = []
    for i,case in enumerate(result["cases"]):
        name = ["control0","control1","target1","target2","target3","target_joint"][i]
        assert case["label"]==name
        log_path = HERE/(name+".log")
        assert sha(log_path)==case["log_sha256"]
        log = log_path.read_text(encoding="utf8")
        assert "num_search_workers: 16" in log
        assert re.search(r"status:\s+"+case["status"]+r"\b",log)
        first = re.search(r"Starting search at\s+([0-9.]+)s",log)
        if case.get("ring") is not None:
            chosen = sources[i]["rows"] if i<2 else rows
            decoded = decode(chosen,case["ring"])
            scores = score(decoded,result["windows"])
            assert scores==case["policy_scores"]
            assert len(set(decoded.values()))==case["input_support"]
            if i<2 or i==5:
                assert scores==expected
            else:
                assert scores[i-2]==expected[i-2]
        notes.append(dict(case=name,status=case["status"],search_start_seconds=float(first[1]) if first else None,
                          branches=case["branches"],conflicts=case["conflicts"],policy_scores=case.get("policy_scores")))
    audit = dict(status="PASS",native_cases=notes,planted_replayed_cells=2018,
                 result_sha256=sha(HERE/"result.json"),checker_sha256=sha(HERE/"check.py"))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2))
    print(audit)


if __name__=="__main__":
    main()
