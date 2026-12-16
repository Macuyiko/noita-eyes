import hashlib
import itertools
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
TIES = HERE.parent/"suffix_ring_all_inside/result.json"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest(values):
    return hashlib.sha256(bytes(values)).hexdigest()


def signature(edges):
    forest = {a for e in edges for a in e[:2]}
    followed = {a:b for a,b,_ in edges}
    if len(followed)!=len(edges):
        return None
    for first in followed:
        hit = set()
        node = first
        while node in followed:
            if node in hit:
                return None
            hit.add(node)
            node = followed[node]
    tags = dict.fromkeys(forest, "")
    for _ in range(4):
        tags = {v:"("+ "".join(sorted(flag+tags[u] for u,w,flag in edges if w==v))+")"
                for v in forest}
    return "".join(sorted(tags[a] for a in forest if a not in followed))


def all_shapes():
    edges = list(itertools.permutations(range(6),2))
    output = set()
    for tree in itertools.combinations(edges,3):
        for color in itertools.product("HT",repeat=3):
            value = signature([(*e,f) for e,f in zip(tree,color,strict=True)])
            if value is not None:
                output.add(value)
    return output


def make_book(third):
    assert len(third)==41
    perm = []
    for code,k in enumerate(third):
        h,t = 2*code+1,2*code+2
        assert k not in (h,t)
        p = list(range(83))
        p[h],p[t],p[k] = k,h,t
        assert sorted(p)==list(range(83)) and p.index(h)==t
        perm.append(p)
    return perm


def replay(deck,word,book):
    assert sorted(deck)==list(range(83))
    outputs = []
    for code in word:
        outputs.append(deck[2*code+1])
        deck = [deck[s] for s in book[code]]
    return outputs


def counts(third):
    return [third[1:].count(x) for x in range(3)]


def normalize(fit,recipe):
    chart,deck = fit["third"],fit["deck"]
    mapping = {0:0}
    normalized = deck[:3]+[None]*80
    for s in range(3):
        left = [i for i in range(1,41) if chart[i]==s]
        right = [i for i in range(1,41) if recipe[i]==s]
        for a,b in zip(left,right,strict=True):
            mapping[a] = b
            normalized[2*b+1:2*b+3] = deck[2*a+1:2*a+3]
    return dict(deck=normalized,word=[mapping[x] for x in fit["word"]],
                deck_sha256=digest(normalized))


def scope(refs):
    for f,val in refs.items():
        p = CORPUS if f==CORPUS.name else ROOT/f if "/" in f else HERE/f
        assert sha(p)==val


def main():
    staged = ["result.json","bidi.json","pool.json","pool_cross.json","pool_bidi.json",
              "minimize.json","pool_shared.json"]
    files = [HERE/x for x in staged]
    first,bidi,pool,cross,pooled,opt,shared = map(read,files)
    for saved in (first,bidi,pool,cross,pooled,opt,shared):
        scope(saved["hashes"])
    rows = read(CORPUS)["full"]
    assert sum(map(len,rows.values()))==1036
    assert len(first["cases"])==first["catalogue"]==44
    signatures = set()
    for case in first["cases"]:
        third = case["third"]
        edges = [(i,(z-1)//2,"H" if z%2 else "T") for i,z in enumerate(third) if z]
        val = signature(edges)
        assert val not in signatures
        signatures.add(val)
        if "control" not in case:
            continue
        source = case["control"]
        book = make_book(third+[0]*(41-len(third)))
        for fit in (source,case["pinned"],case["blind"]):
            if "word" in fit:
                assert replay(fit["deck"],fit["word"],book)==source["body"]
        for phase in ("pinned","blind","w3"):
            if phase in case:
                s = {"pinned":"pin","blind":"blind","w3":"w3"}[phase]
                assert sha(HERE/(case["name"]+"_"+s+".log"))==case[phase]["log_sha256"]
    assert signatures==all_shapes()
    for case in bidi["cases"]:
        third = case["third"]
        direct = third+[0]*(41-len(third))
        reverse = [z+(1 if z%2 else -1) if z else 0 for z in direct]
        for k in ("positive","blind"):
            fit = case[k]
            raw = case["control"]["body"]
            assert replay(fit["deck"],fit["word"],make_book(direct))==raw
            assert replay(fit["reverse"]["deck"],fit["reverse"]["word"],make_book(reverse))==raw[::-1]
    capacity = cross["capacities"]
    assert capacity==pooled["capacities"]==[27,9,4]
    ref = pool["unrestricted"]
    assert counts(ref["third"])==capacity
    recipe = [0]+[s for s,n in enumerate(capacity) for _ in range(n)]
    book = make_book(recipe)
    panels = {}
    raw_fits = dict(pooled["cases"],W3=ref)
    assert set(raw_fits)==set(rows)
    for name,row in rows.items():
        x = raw_fits[name]
        assert counts(x["third"])==capacity
        fixed = normalize(x,recipe)
        assert replay(fixed["deck"],fixed["word"],book)==row[3:]
        panels[name] = fixed
    assert replay(opt["deck"],opt["word"],make_book(opt["third"]))==rows["W3"][3:]
    assert sum(z!=0 for z in opt["third"])==9
    assert opt["status"]=="FEASIBLE"
    conflicts = []
    for t in read(TIES)["retained"]:
        a,b = t["cells"]
        x,y = (panels[p]["word"][i-3] for p,i in (a,b))
        first_role = "parent" if not x else recipe[x]
        second_role = "parent" if not y else recipe[y]
        if first_role!=second_role or (a[0]==b[0] and x!=y):
            conflicts.append(dict(cells=(a,b),inputs=(x,y),roles=(first_role,second_role)))
    assert conflicts
    for stage in shared["stages"].values():
        for mode in ("pin","blind","eyes"):
            fit = stage.get(mode,{})
            if "deck" not in fit:
                continue
            ct = ({p:r[3:] for p,r in rows.items()} if mode=="eyes" else shared["source"])
            for p,word in fit["words"].items():
                assert replay(fit["deck"],word,make_book(fit["third"]))==ct[p]
    witness = HERE/"witness.json"
    witness.write_text(json.dumps(dict(model="single common parent, independent entry decks",
        recipe=recipe,capacity=capacity,panels=panels,first_raw=3,role_disagreements=conflicts),
        separators=(",",":")),encoding="utf-8")
    archive = dict(status="PASS",catalogue=44,body_cells=sum(len(p["word"]) for p in panels.values()),
                   capacity=capacity,conflicts=len(conflicts),min_cost=opt["observed_nonroot"],
                   hashes={p.name:sha(p) for p in (*files,witness,Path(__file__))})
    (HERE/"audit.json").write_text(json.dumps(archive,indent=2)+"\n",encoding="utf-8")
    print("panels",len(panels),"scope",archive["body_cells"],"ties in conflict",len(conflicts),
          "sample",conflicts[0],flush=True)


if __name__=="__main__":
    main()
