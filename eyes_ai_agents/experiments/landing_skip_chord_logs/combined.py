import hashlib
import json
import runpy
import time
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = HERE.parent/"landing_skip_sparse_modes/run.py"
rank_driver = runpy.run_path(str(OLD))


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def local_domains(logs,audited,available):
    by_word = {tuple(w):i for i,w in enumerate(available)}
    index = {i:by_word[tuple(logs["candidates"][i])] for i in logs["tied"]}
    assert sorted(index.values())==list(range(len(available)))
    return [(frozenset(index[i] for i in t["flags"]),[frozenset(index[i] for i in bits) for bits in t["masks"]])
            for t in audited["tables"]]


def table_step(selected,tables):
    picked = set(selected)
    for i,(flags,masks) in enumerate(tables):
        state = picked&flags
        if state in masks:
            continue
        extensions = {m-state for m in masks if state<=m}
        minimal = [s for s in extensions if not any(t<s for t in extensions)]
        return dict(table=i, additions=sorted(sorted(s) for s in minimal))
    return None


def search(rows, ties, old, logs, audited):
    words,pairs,labels,available,modes = rank_driver["prepare"](rows,ties)
    assert [list(w) for w in available]==old["available"]
    tables = local_domains(logs,audited,available)
    cached = {tuple(p["chosen"]):p["certificate"] for p in old["proofs"]}
    proofs = {}
    reused = 0
    start = time.monotonic()
    results = []

    def extend(selected,cap,seen):
        nonlocal reused
        if time.monotonic()-start>=120:
            raise TimeoutError
        if selected in seen:
            return None
        seen.add(selected)
        if selected not in proofs:
            row = table_step(selected,tables)
            if row is None:
                if selected in cached:
                    certificate = cached[selected]
                    reused += 1
                else:
                    certificate = rank_driver["certify"](pairs,labels,available,modes,selected)
                row = dict(rank=certificate)
            proofs[selected] = row
        else:
            row = proofs[selected]
        if "table" in row:
            adds = row["additions"]
        elif row["rank"] is None:
            return selected
        else:
            adds = [[i] for i in row["rank"]["children"]]
        for extra in adds:
            if len(selected)+len(extra)<=cap:
                survivor = extend(tuple(sorted((*selected,*extra))),cap,seen)
                if survivor is not None:
                    return survivor
        return None

    for cap in range(5):
        seen = set()
        try:
            passed = extend((),cap,seen)
        except TimeoutError:
            results.append(dict(cap=cap,status="UNKNOWN",visited=len(seen)))
            break
        results.append(dict(cap=cap,status="SURVIVES" if passed is not None else "EXCLUDED",
                            visited=len(seen),survivor=passed))
        if passed is not None:
            break
    return dict(checks=results,reused=reused,seconds=time.monotonic()-start,
        proofs=[dict(selected=k,rule=v) for k,v in sorted(proofs.items())])


def main():
    out = HERE/"combined.json"
    assert not out.exists()
    corpus,source,policy = (rank_driver[k] for k in ("CORPUS","SOURCES","POLICY"))
    rows = [s["rows"] for s in read(source)] + [read(corpus)["full"]]
    assert all(sum(map(len,r.values()))==1036 for r in rows)
    ties = read(policy)["retained"]
    old_path = OLD.with_name("result.json")
    logs_path,audit_path = HERE/"result.json",HERE/"audit.json"
    outcomes = []
    for i,(r,o,l,a) in enumerate(zip(rows,read(old_path)["cases"],read(logs_path)["cases"],
            read(audit_path)["cases"],strict=True)):
        ans = search(r,ties,o,l,a)
        outcomes.append(ans)
        print(i,ans["checks"],"reused",ans["reused"],"seconds",round(ans["seconds"],2),flush=True)
    inputs = [corpus,source,policy,old_path,logs_path,audit_path,OLD,Path(__file__).resolve(),HERE/"COMBINED_PLAN.md"]
    out.write_text(json.dumps(dict(cases=outcomes,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in inputs}),
        separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()
