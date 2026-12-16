import itertools
import json
import subprocess
from collections import defaultdict
from pathlib import Path

from run import CORPUS, HERE, POLICY, ROOT, read, sha


def verified_graph(rows):
    triples = {(panel,i):row[i-2:i+1] for panel,row in rows.items() for i in range(3,len(row))}
    by_end = defaultdict(set)
    for a,b,c in triples.values():
        if a!=c:
            by_end[a,c].add(b)
    return triples,by_end


def verify_source(source,ties,base):
    maps,parts = source["maps"],source["parts"]
    assert all(sorted(p)==list(range(83)) for p in maps)
    for p in maps:
        assert sum(p[p[a]]==a for a in range(83))==2
        assert all(p[p[a]]==a or p[p[p[a]]]==a for a in range(83))
        assert all(p[a]!=a for a in range(83))
    traces = {}
    for b in range(83):
        for a in range(83):
            if a==b:
                continue
            emissions = [m[m[a]] if m[a]==b else m[a] for m in maps]
            assert b not in emissions and len(set(emissions))==len(maps)
            assert all(c==a or parts[c]!=parts[a] for c in emissions)
            traces[a,b] = {x:i for i,x in enumerate(emissions)}
    trials = {}
    rows = source["rows"]
    for p,row in rows.items():
        assert row[:3]==base[p][:3] and len(row)==len(base[p])
        for i in range(3,len(row)):
            a,b,c = row[i-2:i+1]
            trials[p,i] = traces[a,b][c]
    assert list(trials.values())==source["inputs"]
    assert all(trials[tuple(l)]==trials[tuple(r)] for l,r in (tie["cells"] for tie in ties))
    return dict(book_sha256=sha(bytes(a for p in maps for a in p)),
                source_sha256=sha(bytes(a for row in rows.values() for a in row)),
                inputs_sha256=sha(bytes(source["inputs"])))


def verify_cnf(path,edges,clique,k):
    with path.open() as f:
        header, *body = f.read().splitlines()
    clauses = [tuple(map(int,line.split())) for line in body]
    assert all(row[-1]==0 for row in clauses)
    actual = {row[:-1] for row in clauses}
    required = set()
    for a in range(83):
        colors = tuple(range(a*k+1,(a+1)*k+1))
        required.add(colors)
        required.update((-x,-y) for x,y in itertools.combinations(colors,2))
    for a,b in edges:
        required.update((-a*k-c,-b*k-c) for c in range(1,k+1))
    for color,a in enumerate(clique[:k],1):
        required.add((a*k+color,))
    assert required==actual and len(required)==len(clauses)
    assert header==f"p cnf {83*k} {len(required)}"


def main():
    first,second = (read(HERE/name) for name in ("result.json","partition.json"))
    for artifact in (first,second):
        assert all(sha((ROOT/path).read_bytes())==value for path,value in artifact["hashes"].items())
    checker = HERE.parent/"ordered_unsat_proof/drat-trim.exe"
    raw = read(CORPUS)["full"]
    ties = read(POLICY)["retained"]
    checked = []
    for i,(initial,partition) in enumerate(zip(first["cases"],second["cases"],strict=True)):
        source = initial["source"]
        rows = source["rows"] if source else raw
        key = verify_source(source,ties,raw) if source else None
        triples,chords = verified_graph(rows)
        assert len(triples)==1009
        repeat = {xy for xy,b in chords.items() if len(b)>1}
        links = {tuple(sorted(pair)) for pair in chords}
        assert len(repeat)==initial["repeated"] and len(links)==partition["edges"]
        assert {tuple(r["pair"]) for r in initial["reciprocal"]}=={
            (a,c) for a,c in repeat if a<c and (c,a) in repeat}
        for r in initial["reciprocal"]:
            a,c = r["pair"]
            for key_name,first_label,last_label in (("forward",a,c),("backward",c,a)):
                values = [triples[tuple(cell)] for cell in r[key_name]]
                assert len({y for x,y,z in values if x==first_label and z==last_label})==len(values)>=2
        clique = initial["clique"]["labels"]
        for arc in initial["clique"]["proof"]:
            a,b,c = triples[tuple(arc["cell"])]
            assert arc["triple"]==[a,b,c] and arc["edge"]==sorted((a,c))
        assert {tuple(arc["edge"]) for arc in initial["clique"]["proof"]}==set(itertools.combinations(clique,2))
        certified = []
        for check in partition["trials"]:
            k = check["k"]
            if check["status"]=="SAT":
                proposed = check["assignment"]
                assert len(proposed)==83 and all(0<=c<k for c in proposed)
                assert all(proposed[a]!=proposed[b] for a,b in links)
                certified.append(dict(k=k,status="SAT"))
                continue
            for file,digest in check["files"].items():
                assert sha((HERE/file).read_bytes())==digest
            tag = f"case{i}_{k}"
            cnf,proof = (HERE/(tag+suffix) for suffix in (".cnf",".drat"))
            verify_cnf(cnf,links,clique,k)
            log = HERE/(tag+".ascii.verify.log")
            verify = subprocess.run([str(checker),str(cnf),str(proof),"-I","-U","-w","-t","20"],
                                    capture_output=True,timeout=30)
            log.write_bytes(verify.stdout+verify.stderr)
            assert verify.returncode==0 and b"s VERIFIED" in verify.stdout
            certified.append(dict(k=k,status="VERIFIED_UNSAT",log_sha256=sha(log.read_bytes())))
        checked.append(dict(key=key,certified=certified,clique=clique,counts=len(links)))
    paths = (HERE/"result.json",HERE/"partition.json",Path(__file__))
    (HERE/"audit.json").write_text(json.dumps(dict(status="PASS",cases=checked,
        hashes={p.name:sha(p.read_bytes()) for p in paths}),indent=2)+"\n",encoding="utf-8")
    print([(r["counts"],[(x["k"],x["status"]) for x in r["certified"]]) for r in checked])


if __name__ == "__main__":
    main()
