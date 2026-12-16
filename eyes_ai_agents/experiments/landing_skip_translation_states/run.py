import hashlib
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
INPUTS = HERE.parent/"suffix_ring_all_inside/result.json"
SOURCE = HERE.parent/"suffix_ring_landing_skip/sources.json"
P = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def transition(a,b,u,p):
    c = (a+u)%p
    return (b+u)%p if c==b else c


def preflight():
    checked = 0
    for p in (3,5,7,11,13):
        for (a,b),u,d in itertools.product(itertools.permutations(range(p),2),range(p),range(p)):
            c = transition(a,b,u,p)
            assert c!=b
            assert transition(c,b,-u,p)==a
            assert (c+d)%p==transition((a+d)%p,(b+d)%p,u,p)
            checked += 1
    return checked


def obstruction(mapping):
    outgoing,incoming = defaultdict(set),defaultdict(set)
    for a,b in mapping:
        outgoing[a].add(b)
        incoming[b].add(a)
    for a,values in sorted(outgoing.items()):
        if len(values)>1:
            return dict(kind="different_images",label=a,choices=sorted(values))
    for b,values in sorted(incoming.items()):
        if len(values)>1:
            return dict(kind="different_preimages",label=b,choices=sorted(values))
    if all(a==b for a,b in mapping):
        return None
    nxt = {a:next(iter(values)) for a,values in outgoing.items()}
    for root in sorted(nxt):
        trail = []
        x = root
        while x in nxt and x not in trail:
            trail.append(x)
            x = nxt[x]
        if x in trail and len(trail)-trail.index(x)<P:
            return dict(kind="short_cycle",cycle=trail[trail.index(x):])
    return None


def aligned(rows,ties):
    windows = []
    for policy in range(3):
        selected = [(i,t["cells"]) for i,t in enumerate(ties) if t["policy"]==policy]
        (p,a),(q,b) = selected[0][1]
        assert [(i,x) for i,x in enumerate(t["cells"] for t in ties if t["policy"]==policy)]==[
            (i,[[p,a+i],[q,b+i]]) for i in range(len(selected))]
        left = rows[p][a-2:a+len(selected)]
        right = rows[q][b-2:b+len(selected)]
        assert len(left)==len(right)==len(selected)+2
        pairs = list(zip(left,right,strict=True))
        witness = obstruction(pairs)
        if not witness:
            windows.append(dict(policy=policy,cells=[[p,a-2,a+len(selected)],[q,b-2,b+len(selected)]],
                                obstruction=None,inequalities=[]))
            continue
        spans = []
        for i,((a0,b0),(a1,b1)) in enumerate(itertools.pairwise(pairs)):
            values = Counter()
            for label,s in [(a0,1),(a1,-1),(b0,-1),(b1,1)]:
                values[label] += s
            form = [[x,c] for x,c in sorted(values.items()) if c]
            spans.append(dict(boundary=i,form=form))
        windows.append(dict(policy=policy,cells=[[p,a-2,a+len(selected)],[q,b-2,b+len(selected)]],
                            obstruction=witness,inequalities=spans,blocked_tie_ids=[j for j,_ in selected]))
    return windows


def replay(rows,ties,ring,codes,windows):
    q = {x:i for i,x in enumerate(ring)}
    inputs = {}
    skips = {}
    for p,row in rows.items():
        for i in range(3,len(row)):
            a,b,c = (q[x] for x in row[i-2:i+1])
            options = [u for u in codes if transition(a,b,u,P)==c]
            assert len(options)==1 and transition(c,b,-options[0],P)==a
            inputs[p,i] = options[0]
            skips[p,i] = (a+options[0])%P==b
    for t in ties:
        l,r = map(tuple,t["cells"])
        assert inputs[l]==inputs[r]
    for item in windows:
        for e in item["inequalities"]:
            assert sum(q[x]*v for x,v in e["form"])%P
        for i in item.get("blocked_tie_ids",[]):
            l,r = map(tuple,ties[i]["cells"])
            assert not (skips[l] and skips[r])
    return dict(replayed=len(inputs), double_skipped=sum(
        all(skips[tuple(c)] for c in e["cells"]) for e in ties))


def main():
    output = HERE/"result.json"
    assert not output.exists()
    src = read(SOURCE)
    rows = [s["rows"] for s in src]+[read(CORPUS)["full"]]
    ties = read(INPUTS)["retained"]
    cases = []
    for i,data in enumerate(rows):
        assert sum(map(len,data.values()))==1036
        windows = aligned(data,ties)
        detail = replay(data,ties,src[i]["ring"],src[i]["codes"],windows) if i<2 else None
        cases.append(dict(windows=windows,control=detail))
        print(i,[(w["obstruction"],len(w["inequalities"])) for w in windows],detail,flush=True)
    deps = [CORPUS,INPUTS,SOURCE,HERE/"PLAN.md",Path(__file__).resolve()]
    data = dict(cases=cases,preflight=preflight(),hashes={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in deps},
                key_hashes=[sha(bytes(s["ring"])) for s in src])
    output.write_text(json.dumps(data,separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()
