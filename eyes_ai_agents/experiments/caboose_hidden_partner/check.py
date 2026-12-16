from collections import defaultdict,deque
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
copies = [("E2",45),("E2",80),("W1",40),("W1",70)]
seqs = [rows[n][s:s+24+2*(n=="W1")] for n,s in copies]


def witness(r,mode):
    lookup = r["replay"]
    heads = {int(k):v for k,v in lookup["heads"].items()}
    hubs = {int(k):v for k,v in lookup["hubs"].items()}
    partner = {int(k):v for k,v in r["partner"].items()}
    k = r["boundary"]
    words = r["word_heads"]
    assert words[0]==words[1] and words[2]==words[3]
    assert words[0]==words[2][:k]+words[2][k+2:]
    a,b = words[2][k:k+2]
    assert (a==b)==(mode=="same")
    assert (partner[a]==partner[b])==(mode!="two")
    if r["legacy"] and k==11:
        assert a==words[0][11]
    for seq,word,reset in zip(seqs,words,lookup["entry"],strict=True):
        deck = reset[:]
        assert sorted(deck)==list(range(83))
        for v,h in zip(seq,word,strict=True):
            assert deck[heads[h]]==v
            dest = hubs[partner[h]]
            deck[heads[h]],deck[dest] = deck[dest],deck[heads[h]]
            assert v not in [deck[x] for x in heads.values()]


def single_hub(r):
    k = r["boundary"]
    base = list(range(24))
    shifted = base[:k]+[24,25]+base[k:]
    equal = defaultdict(list)
    unequal = []
    def link(a,b,why):
        equal[a].append((b,why))
        equal[b].append((a,why))
    for (name,start),seq,w in zip(copies,seqs,[base,base,shifted,shifted],strict=True):
        for t,v in enumerate(seq):
            preceding = [i for i in range(t) if seq[i]==v]
            if not preceding:
                unequal.extend((w[t],w[i],[name,start+t,start+i,"new eye"]) for i in range(1,t))
            else:
                j = preceding[-1]+1
                assert j<t
                link(w[t],w[j],[name,start+t,start+j,"last head"])
                unequal.extend((w[t],w[i],[name,start+t,start+i,"intervening head"]) for i in range(j+1,t))
    if r["same"]:
        link(24,25,["same gap"])
    else:
        unequal.append((24,25,["distinct gap"]))
    if r["legacy"] and k==11:
        link(24,11,["legacy tie"])
    best = None
    for a,b,why in unequal:
        q = deque([a])
        prev = {a:None}
        while q and b not in prev:
            u = q.popleft()
            for v,edge in equal[u]:
                if v not in prev:
                    prev[v] = (u,edge)
                    q.append(v)
        if b in prev:
            path = []
            u = b
            while prev[u] is not None:
                u,edge = prev[u]
                path.append(edge)
            if best is None or len(path)<len(best["equal"]):
                best = dict(equal=path[::-1],unequal=why)
    return best

checks = []
for file in ("result.json","one.json"):
    r = json.loads((here/file).read_bytes())
    for p,digest in r["hashes"].items():
        assert hashlib.sha256((root/p).read_bytes()).hexdigest()==digest
    for case in r["results"]:
        if file=="one.json":
            cert = single_hub(case)
            assert (cert is None)==(case["status"]=="sat")
            if cert:
                checks.append(dict(boundary=case["boundary"],same=case["same"],legacy=case["legacy"],certificate=cert))
        if case["status"]=="sat":
            witness(case,case.get("mode","same" if case.get("same") else "hub"))
print("PASS independent replay and all single-hub decisions",checks)
(here/"certificates.json").write_text(json.dumps(checks,indent=2)+"\n")
