import hashlib
import itertools
import json
from collections import defaultdict, deque
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
PREVIOUS = HERE.parent/"landing_skip_four_cycle_completion/witnesses.json"
N = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pattern(values):
    owners = {}
    return tuple(owners.setdefault(a,len(owners)) for a in values)


def trace(state,word,maps):
    a,b = state
    result = []
    for u in word:
        p = maps[u]
        c = p[b] if p[a]==b else p[a]
        result.append(c)
        a,b = b,c
    return result,(a,b)


def literal_states(rows):
    seen = defaultdict(dict)
    for panel,row in rows.items():
        for i in range(3,len(row)):
            a,b = row[i-2:i]
            seen[a].setdefault(b,(panel,i))
    return seen


def cycle(p,a):
    out = [a]
    while p[out[-1]]!=a:
        out.append(p[out[-1]])
    return out


def actual_certificate(p,states):
    known = {a:cycle(p,a) for a in range(N)}
    lengths = {a:len(part) for a,part in known.items()}
    if len(set(lengths.values()))>1:
        short = min(lengths,key=lengths.get)
        long = max(lengths,key=lengths.get)
        j = 2*lengths[short]+1
        left = (short,next(b for b in states[short] if b!=p[short]))
        right = (long,next(b for b in states[long] if b!=p[long]))
        positions = (0,j-1)
        kind = "unequal_cycles"
    elif lengths[0]==N:
        a = max(states,key=lambda a:len(states[a]))
        phase = {x:i for i,x in enumerate(known[a])}
        ordinary = sorted((phase[b],b) for b in states[a] if b!=p[a])
        assert len(ordinary)>=2
        rank,b = min(ordinary,key=lambda item: min(2*(84-item[0]),2*item[0]+1))
        left = (a,b)
        right = (a,next(b2 for _,b2 in ordinary if b2!=b))
        first = 2*(84-rank)
        second = 2*rank+1
        j = min(first,second)
        positions = (0,j-1) if first<second else (1,j-1)
        kind = "full_cycle"
        assert j<=67
    else:
        assert all(a==p[a] for a in range(N))
        return None
    assert j<=83 and left[1]!=p[left[0]] and right[1]!=p[right[0]]
    outputs = [trace(state,[0]*j,[p])[0] for state in (left,right)]
    x,y = positions
    assert outputs[0][x]==outputs[0][y] and outputs[1][x]!=outputs[1][y]
    return dict(kind=kind,states=[left,right],raw_cells=[states[a][b] for a,b in (left,right)],
                output_length=j,output_positions=positions,outputs=outputs)


def actual_book(book,rows,states,seed,mode):
    key = book["maps"]
    decoded = book["inputs"]
    assert len(key)==37
    checks = []
    for u,p in enumerate(key):
        result = actual_certificate(p,states)
        assert result is not None and result["output_length"]==3
        prefix = []
        for (panel,index),state in zip(result["raw_cells"],result["states"],strict=True):
            word = decoded[panel][:index-3]
            outputs,reached = trace(seed,word,key)
            assert outputs==rows[panel][3:index] and reached==state
            prefix.append(word)
        result.update(code=u,root_prefix_words=prefix)
        checks.append(result)
    return dict(mode=mode,sha256=book["book_sha256"],checks=checks)


def universal_small():
    checked = {}
    for n in range(4,8):
        states = tuple(itertools.permutations(range(n),2))
        failed = 0
        identity = tuple(range(n))
        for p in itertools.permutations(range(n)):
            expected = pattern(trace(states[0],[0]*4,[p])[0])
            same = all(pattern(trace(state,[0]*4,[p])[0])==expected for state in states[1:])
            assert same==(p==identity)
            failed += not same
        checked[n] = failed
    return checked


def composite():
    m = 5
    maps = [[(a//m)*m+(a+u)%m for a in range(2*m)] for u in (0,1,4)]
    states = list(itertools.permutations(range(2*m),2))
    for state in states:
        assert len({trace(state,[u],maps)[0][0] for u in range(len(maps))})==len(maps)
    distances = {(0,m):[]}
    pending = deque(distances)
    while pending:
        s = pending.popleft()
        for i in range(len(maps)):
            _,r = trace(s,[i],maps)
            if r not in distances:
                distances[r] = distances[s]+[i]
                pending.append(r)
    assert all(a//m!=b//m for a,b in distances)
    assert len(distances)==50
    permutations = []
    for a,b in distances:
        first_half = a//m
        first = tuple(first_half*m+(a+t)%m for t in range(m))
        second = tuple((1-first_half)*m+(b+t)%m for t in range(m))
        shift = first+second
        assert shift[0]==a and shift[m]==b
        assert all(p[shift[x]]==shift[p[x]] for p in maps for x in range(2*m))
        permutations.append(shift)
    for i in range(5):
        for word in itertools.product(range(len(maps)),repeat=i):
            wanted = pattern(trace((0,m),word,maps)[0])
            assert all(pattern(trace(state,word,maps)[0])==wanted for state in distances)
    return dict(maps=maps,root=(0,m),reachable=len(distances),commuting=len(permutations))


def shifts():
    def encode(seed,word):
        outputs = []
        for u in word:
            seed = (seed+u)%N
            outputs.append(seed)
        return outputs

    words = [(),(1,)*85,(2,)*42,(1,2,2,1,1,2),(2,1,2,1,2,1)*10]
    for word in words:
        base = encode(0,word)
        for seed in range(N):
            assert encode(seed,word)==[(x+seed)%N for x in base]
            assert pattern(encode(seed,word))==pattern(base)
        assert all(a!=b for a,b in zip(base,base[1:]))
    return len(words)*N


def main():
    rows = read(CORPUS)["full"]
    root, = {tuple(r[1:3]) for r in rows.values()}
    states = literal_states(rows)
    assert len(states)==N and min(map(len,states.values()))>=2
    assert max(map(len,states.values()))==19
    assert sum(len(r)-3 for r in rows.values())==1009
    if len({r[3] for r in rows.values()})<2:
        raise AssertionError("need more than one input at the common root")
    prior = read(PREVIOUS)
    books = [actual_book(book,rows,states,root,case["name"])
             for case in prior["books_by_mode"] for book in case["books"]]
    sample = [list(p) for p in (tuple((a+1)%N for a in range(N)),tuple((a-1)%N for a in range(N)))]
    examples = [actual_certificate(p,states) for p in sample]
    report = dict(root=root,states=states,root_outputs={name:r[3] for name,r in rows.items()},
                  witnesses=books,translation_examples=examples,universal_small=universal_small(),
                  control_composite=composite(),shift_control_checks=shifts(),hashes={
                      p.relative_to(ROOT).as_posix():sha(p) for p in (CORPUS,PREVIOUS,Path(__file__),
                                                                     HERE/"PLAN.md")})
    with (HERE/"result.json").open("x",encoding="utf-8") as handle:
        json.dump(report,handle,separators=(",",":"))
    print("states",sum(map(len,states.values())),"books",len(books),
          "small nonidentity",sum(report["universal_small"].values()))
    for x in books:
        q = x["checks"][0]
        print(x["mode"],q["raw_cells"],q["states"],q["outputs"])


if __name__=="__main__":
    main()
