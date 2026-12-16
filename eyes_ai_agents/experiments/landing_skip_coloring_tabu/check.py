import hashlib
import itertools
import json
from collections import Counter

from run import CORPUS, HERE, POLICY, REFIT, ROOT, graph, read, sha


def verify_trace(maps,rows,ties):
    count = len(maps[0])
    assert all(sorted(p)==list(range(count)) for p in maps)
    readout = {}
    inv = [[p.index(a) for a in range(count)] for p in maps]
    for a,b in itertools.permutations(range(count),2):
        options = {}
        for i,p in enumerate(maps):
            x = p[p[a]] if p[a]==b else p[a]
            assert x!=b and x not in options
            options[x] = i
            older = inv[i][x]
            assert (inv[i][b] if older==b else older)==a
        readout[a,b] = options
    cells = {(p,i):readout[x[i-2],x[i-1]][x[i]]
             for p,x in rows.items() for i in range(3,len(x))}
    assert len(cells)==1009
    assert all(cells[tuple(l)]==cells[tuple(r)] for l,r in (t["cells"] for t in ties))
    return list(cells.values())


def verify_graph(g, case):
    valid = lambda a: sum(a[x]==a[y] for x,y in g["edges"])
    assert len(g["pins"])==case["vertices"] and len(g["edges"])==case["edges"]
    raw = json.dumps(g,separators=(",",":")).encode("ascii")
    assert case["graph_sha256"] == hashlib.sha256(raw).hexdigest()
    for i,rec in enumerate(case["runs"]):
        colors = rec["colors"]
        assert rec["seed"] == 966100+case["k"]*100+i
        assert len(colors)==case["vertices"] and all(0<=c<case["k"] for c in colors)
        assert all(p<0 or p==c for p,c in zip(g["pins"],colors))
        assert valid(colors) == rec["score"]
        steps,best_at,restarts,checks = rec["record"]
        assert 0<=best_at<=steps<=150000 and restarts>0
        assert checks == (steps+1023)//1024 or (steps%1024==0 and checks==1+steps//1024)
    best = min(case["runs"],key=lambda x:(x["score"],x["seed"]))
    assert [best["score"],best["seed"]]==[case["best_score"],case["best_seed"]]
    return best["colors"]


def verify_sat(g, k, record, incumbent, rows, ties):
    remaining = {i*k+c+1 for i,c in enumerate(incumbent) if g["pins"][i]<0}
    assert len(remaining)==record["initial"] and len(record["cores"])<=64
    for core in record["cores"]:
        assert core and len(set(core))==len(core) and set(core).issubset(remaining)
        remaining.difference_update(core)
    if record["status"]=="SAT":
        colors = record["colors"]
        assert all(colors[a]!=colors[b] for a,b in g["edges"])
        assert all(record["maps"][colors[i]][a]==b for a,b,i in g["edge_id"])
        assert all(colors[(lit-1)//k]==(lit-1)%k for lit in remaining)
        assert sum(a!=b for a,b in zip(colors,incumbent))==record["changed"]
        assert verify_trace(record["maps"],rows,ties)==record["replay"]["inputs"]


def verify_exchange(g,record,original,rows,ties):
    colors = original.copy()
    for move in record["exchanges"]:
        u,v,c = (move[k] for k in ("vertex","other","color"))
        src = colors[u]
        group = set(move["flipped"])
        assert colors[u]==colors[v] and src!=c
        assert u in group and v not in group
        assert all(g["pins"][i]<0 and colors[i] in (src,c) for i in group)
        assert sum(colors[a]==colors[b] for a,b in g["edges"])==move["before"]
        for i in group:
            colors[i] = c if colors[i]==src else src
        assert sum(colors[a]==colors[b] for a,b in g["edges"])==move["after"]<move["before"]
    assert colors==record["colors"]
    assert sum(colors[a]==colors[b] for a,b in g["edges"])==record["score"]
    if record["score"]==0:
        assert all(record["maps"][colors[i]][a]==b for a,b,i in g["edge_id"])
        assert verify_trace(record["maps"],rows,ties)==record["replay"]["inputs"]


def main():
    base = read(HERE/"result.json")
    repairs = read(HERE/"repair.json")
    exchanges = read(HERE/"exchange.json")
    for product, root in ((base,ROOT),(repairs,HERE),(exchanges,HERE)):
        assert all(sha(root/path)==digest for path,digest in product["hashes"].items())
    ties = read(POLICY)["retained"]
    corpus = read(CORPUS)["full"]
    refits = {x["k"]:x["table"] for x in read(REFIT)["cases"] if x["name"].startswith("eyes")}
    verified = []
    for trial,r,ex in zip(base["cases"],repairs["cases"],exchanges["cases"],strict=True):
        k = trial["k"]
        assert r["k"]==ex["k"]==k
        data = trial["control"]
        rows,maps = data["rows"],data["maps"]
        assert verify_trace(maps,rows,ties)==data["inputs"]
        assert sum(map(len,rows.values()))==1036
        assert all(row[:3]==corpus[panel][:3] and len(row)==len(corpus[panel]) for panel,row in rows.items())
        g = graph(rows,ties,[{p[a] for p in maps} for a in range(83)])
        incumbent = verify_graph(g,trial)
        near = trial["known_colors"].copy()
        i = next(i for i,x in enumerate(g["pins"]) if x<0)
        near[i] = (near[i]+1)%k
        verify_sat(g,k,r["checks"]["near"],near,rows,ties)
        verify_sat(g,k,r["checks"]["blind"],incumbent,rows,ties)
        assert r["checks"]["near"]["status"]=="SAT"
        verify_exchange(g,ex["near"],near,rows,ties)
        for move,orig in zip(ex["blind"],trial["runs"],strict=True):
            assert move["seed"]==orig["seed"]
            verify_exchange(g,move,orig["colors"],rows,ties)
        assert ("actual" in r)==(r["checks"]["blind"]["status"]=="SAT")
        assert ("actual" in ex)==any(v["score"]==0 for v in ex["blind"])
        if "actual" in r or "actual" in ex:
            g = graph(corpus,ties,list(map(set,refits[k])))
            if "actual" in r:
                a = r["actual"]
                incumbent = verify_graph(g,a["direct"])
                verify_sat(g,k,a["repair"],incumbent,corpus,ties)
            if "actual" in ex:
                a = ex["actual"]
                verify_graph(g,a["direct"])
                for newer,older in zip(a["exchanged"],a["direct"]["runs"],strict=True):
                    verify_exchange(g,newer,older["colors"],corpus,ties)
        pairs = list(zip(trial["known_colors"],incumbent,strict=True))
        rename_bound = len(pairs)-sum(max(Counter(b for a,b in pairs if a==c).values()) for c in range(k))
        verified.append(dict(k=k,direct=trial["best_score"],exact=r["checks"]["blind"]["status"],
                             exchanges=min(v["score"] for v in ex["blind"]),
                             graph_vertices=len(incumbent),
                             wrong_after_any_renaming_at_least=rename_bound,
                             planted_key_sha256=hashlib.sha256(bytes(a for p in maps for a in p)).hexdigest(),
                             planted_inputs_sha256=hashlib.sha256(bytes(data["inputs"])).hexdigest(),
                             planted_rows_sha256=hashlib.sha256(bytes(a for p in rows.values() for a in p)).hexdigest(),
                             eyes_run="actual" in r or "actual" in ex))
    paths = (HERE/"result.json",HERE/"repair.json",HERE/"exchange.json",HERE/"check.py")
    (HERE/"audit.json").write_text(json.dumps(dict(status="PASS",verified=verified,
        hashes={p.name:sha(p) for p in paths}),indent=2)+"\n",encoding="utf-8")
    print(verified)


if __name__=="__main__":
    main()
