from hashlib import sha256
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N = 83
CAP = 1_000_000


def prefix_edges(rows):
    nodes = {():0}
    edges = []
    for row in rows:
        prefix = ()
        for eye in row:
            child = prefix+(eye,)
            if child not in nodes:
                nodes[child] = len(nodes)
                edges.append((nodes[prefix],nodes[child],eye))
            prefix = child
    return edges


def search(rows,k,shift,breadth=False):
    edges = prefix_edges(rows)
    children = [[] for _ in range(1+len(edges))]
    for parent,child,eye in edges:
        children[parent].append((child,eye))
    if breadth:
        depth = [0]*(1+len(edges))
        for parent,child,_ in edges:
            depth[child] = depth[parent]+1
        edges.sort(key=lambda edge:depth[edge[1]])
    full = (1<<N)-1
    live = (1<<k)-1
    requirements = [{} for _ in children]
    for parent in range(len(children)-1,-1,-1):
        for child,eye in children[parent]:
            required = requirements[parent]
            required[eye] = required.get(eye,full)&live
            for card,mask in requirements[child].items():
                flipped = int(f"{mask>>k:0{N-k}b}"[::-1],2)<<k
                both = mask|flipped
                before = ((both>>shift)|(both<<(N-shift)))&full
                required[card] = required.get(card,full)&before
    if any(not domain for required in requirements for domain in required.values()):
        return dict(status="UNSAT",visits=0,deepest=0,edges=len(edges),key=None)
    reset_domains = requirements[0]
    requirements = [tuple(item for item in required.items() if item[1]!=full)
                    for required in requirements]
    layouts = [None]*(1+len(edges))
    layouts[0] = tuple(range(N))
    head_class = [-1]*k
    initial = [-1]*N
    occupied = [False]*N
    visits = 0
    deepest = 0

    def visit(i):
        nonlocal visits,deepest
        visits += 1
        deepest = max(deepest,i)
        if i==len(edges):
            return True
        parent,child,eye = edges[i]
        deck = layouts[parent]
        start = initial[eye]
        cut = deck[-shift:]+deck[:-shift]
        moved = (cut,cut[:k]+cut[k:][::-1])
        for head,slot in enumerate(deck[:k]):
            if ((start>=0 and start!=slot) or (start<0 and occupied[slot])
                    or not reset_domains[eye]&(1<<slot)):
                continue
            if start<0:
                initial[eye],occupied[slot] = slot,True
            old = head_class[head]
            for bit in range(2) if old<0 else (old,):
                if visits>=CAP:
                    break
                head_class[head] = bit
                layouts[child] = moved[bit]
                if any(initial[future]>=0 and not (1<<moved[bit].index(initial[future]))&domain
                       for future,domain in requirements[child]):
                    continue
                if visit(i+1):
                    return True
            head_class[head] = old
            if start<0:
                initial[eye],occupied[slot] = -1,False
        return False

    key = None
    if visit(0):
        reset = [-1]*N
        unused = iter(eye for eye,s in enumerate(initial) if s<0)
        for eye,slot in enumerate(initial):
            if slot>=0:
                reset[slot] = eye
        reset = [next(unused) if eye<0 else eye for eye in reset]
        key = (reset,[max(0,c) for c in head_class])
    return dict(status="SAT" if key else "UNKNOWN" if visits>=CAP else "UNSAT",
                visits=visits,deepest=deepest,edges=len(edges),key=key)


def replay(row,k,shift,key):
    deck,classes = key
    deck = deck.copy()
    for t,eye in enumerate(row):
        head = deck.index(eye)
        if head>=k:
            return t
        deck = deck[-shift:]+deck[:-shift]
        if classes[head]:
            deck[k:] = deck[k:][::-1]
    return len(row)


def plants():
    rng = Random(555)
    k,shift = 5,27
    reset = rng.sample(range(N),N)
    classes = [0,1,1,0,1]
    rows = []
    stem = [rng.randrange(k) for _ in range(4)]
    for i in range(9):
        heads = stem+[i%k]+[rng.randrange(k) for _ in range(97 if i==0 else 9)]
        deck = reset.copy()
        row = []
        for head in heads:
            row.append(deck[head])
            deck = deck[-shift:]+deck[:-shift]
            if classes[head]:
                deck[k:] = deck[k:][::-1]
        rows.append(row)
    results = {}
    for name,data in (("prefix",[r[:14] for r in rows]),("full",[rows[0]])):
        found = search(data,k,shift)
        print("plant",name,{p:v for p,v in found.items() if p!="key"},flush=True)
        if found["status"]!="SAT":
            assert name=="full" and found["status"]=="UNKNOWN",(name,found)
            results[name] = found
            continue
        key = found["key"]
        def reflect(index):
            return (k-1-index)%N
        mirror = ([key[0][reflect(i)] for i in range(N)],key[1][::-1])
        for r in data:
            assert replay(r,k,shift,key)==replay(r,k,N-shift,mirror)==len(r)
        if name=="prefix":
            found["frozen_extension"] = [replay(r,k,shift,key)-14 for r in rows]
            found["plant_rows"] = data
        results[name] = found
    assert search([[0,0]],k,shift)["status"]=="UNSAT"
    return results,sha256(bytes(reset+classes)).hexdigest()


if __name__=="__main__":
    control,plant_hash = plants()
    source = ROOT/"data/corpus.json"
    parent = ROOT/"experiments/cut_reserve_motifs/long_result.json"
    raw = json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    rows = {n:r[1:] for n,r in raw.items()}
    inventory = json.loads(parent.read_bytes())["results"]["1"]["outcomes"]
    results = {}
    breadth_plant = search(control["prefix"]["plant_rows"],5,27,breadth=True)
    assert breadth_plant["status"]=="SAT",breadth_plant
    for params,(status,_) in inventory.items():
        k,shift = map(int,params.split(","))
        if status!="SAT" or not 5<=k<=7 or shift>N-shift:
            continue
        cases = {}
        for name,data in (("prefix",[r[:14] for r in rows.values()]),
                          ("breadth14",[r[:14] for r in rows.values()]),
                          ("breadth8",[r[:8] for r in rows.values()]),("W1",[rows["W1"]])):
            if name=="W1" and control["full"]["status"]!="SAT":
                continue
            if name=="breadth8" and cases["breadth14"]["status"]!="UNKNOWN":
                continue
            case = search(data,k,shift,breadth=name.startswith("breadth"))
            if case["key"]:
                assert all(replay(r,k,shift,case["key"])==len(r) for r in data)
                case["frozen_lengths"] = {n:replay(r,k,shift,case["key"]) for n,r in rows.items()}
            cases[name] = case
            print(params,name,{p:v for p,v in case.items() if p!="key"},flush=True)
        results[params] = cases
    paths = (source,parent,HERE/"PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"result.json").write_text(json.dumps(dict(results=results,plant=control,breadth_plant=breadth_plant,
        plant_hash=plant_hash,hashes=hashes),indent=2)+"\n")
