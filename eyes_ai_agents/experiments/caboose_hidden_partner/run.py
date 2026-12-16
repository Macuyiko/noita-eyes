import hashlib
import itertools
import json
from pathlib import Path

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json","experiments/caboose_flanks/continuation.json",
         "experiments/caboose_gap_swaps/result.json","experiments/caboose_hidden_partner/PLAN.md",
         "experiments/caboose_hidden_partner/run.py"]
COPIES = [("E2",45),("E2",80),("W1",40),("W1",70)]


def replay(seqs, words, partner, width):
    heads = sorted(set(partner))
    hubs = sorted(set(partner.values()))
    pos_h = {v:i for i,v in enumerate(heads)}
    pos_p = {v:len(heads)+i for i,v in enumerate(hubs)}
    assert len(heads)+len(hubs)<=width
    decks = []
    for seq,word in zip(seqs,words,strict=True):
        tokens = list(range(width))
        label = {}
        for eye,h in zip(seq,word,strict=True):
            a,b = pos_h[h],pos_p[partner[h]]
            assert label.setdefault(tokens[a],eye)==eye
            tokens[a],tokens[b] = tokens[b],tokens[a]
        assert len(set(label.values()))==len(label)
        unused = iter(sorted(set(range(width))-set(label.values())))
        reset = [label[i] if i in label else next(unused) for i in range(width)]
        deck = reset[:]
        for eye,h in zip(seq,word,strict=True):
            a,b = pos_h[h],pos_p[partner[h]]
            assert deck[a]==eye
            deck[a],deck[b] = deck[b],deck[a]
        decks.append(reset)
    return dict(heads=pos_h,hubs=pos_p,entry=decks)


def solve(seqs, patterns, equal, different, width=83):
    count = max(max(p) for p in patterns)+1
    h = [z3.Int(f"h{i}") for i in range(count)]
    p = [z3.Int(f"p{i}") for i in range(count)]
    solver = z3.Solver()
    solver.set(timeout=5000)
    solver.add(*(z3.And(0<=v,v<=i) for lookup in (h,p) for i,v in enumerate(lookup)))
    for i,j in itertools.combinations(range(count),2):
        solver.add(z3.Implies(h[i]==h[j],p[i]==p[j]))
    solver.add(*(lookup[i]==lookup[j] for lookup,i,j in [(h,*ij) for ij in equal["head"]]+[(p,*ij) for ij in equal["hub"]]))
    solver.add(*(lookup[i]!=lookup[j] for lookup,i,j in [(h,*ij) for ij in different["head"]]+[(p,*ij) for ij in different["hub"]]))
    head_count = z3.Sum(*(z3.If(z3.And(*(h[i]!=h[j] for j in range(i))),1,0) for i in range(count)))
    hub_count = z3.Sum(*(z3.If(z3.And(*(p[i]!=p[j] for j in range(i))),1,0) for i in range(count)))
    solver.add(head_count+hub_count<=width)
    for seq,word in zip(seqs,patterns,strict=True):
        prev = {}
        hub_before = []
        for t,(eye,symbol) in enumerate(zip(seq,word,strict=True)):
            hub = z3.IntVal(-1)
            origin = z3.IntVal(-1)
            for j,earlier in enumerate(word[:t]):
                hub = z3.If(p[earlier]==p[symbol],j,hub)
                origin = z3.If(h[earlier]==h[symbol],hub_before[j],origin)
            hub_before.append(hub)
            solver.add(origin==prev.get(eye,-1))
            prev[eye] = t
    outcome = solver.check()
    r = dict(status=str(outcome))
    if outcome==z3.unknown:
        r["reason"] = solver.reason_unknown()
    if outcome==z3.sat:
        m = solver.model()
        hs = [m.eval(x).as_long() for x in h]
        ps = [m.eval(x).as_long() for x in p]
        words = [[hs[i] for i in pattern] for pattern in patterns]
        partner = dict(zip(hs,ps,strict=True))
        r.update(word_heads=words,partner=partner,replay=replay(seqs,words,partner,width))
    return r


def main():
    empty = {"head":[],"hub":[]}
    assert solve([[0,1,0]],[[0,1,0]],empty,{"head":[(0,1)],"hub":[]},4)["status"]=="unsat"
    assert solve([[0,2,0]],[[0,0,0]],empty,empty,4)["status"]=="sat"
    corpus,prior,bridge = [json.loads((ROOT/p).read_bytes()) for p in FILES[:3]]
    rows = corpus["full"]
    assert sum(map(len,rows.values()))==1036
    assert [c["boundary"] for c in prior["cases"]]==[11,12]
    results = []
    for boundary,mode,legacy in itertools.product((11,12),("same","hub","two"),(False,True)):
        seqs = [rows[n][t:t+24+2*(n=="W1")] for n,t in COPIES]
        base = list(range(24))
        patterns = [base,base,base[:boundary]+[24,25]+base[boundary:],base[:boundary]+[24,25]+base[boundary:]]
        equal = {"head":([(24,25)] if mode=="same" else [])+([(24,11)] if legacy and boundary==11 else []),
                 "hub":([(24,25)] if mode=="hub" else [])}
        different = {"head":([(24,25)] if mode!="same" else []),
                     "hub":([(24,25)] if mode=="two" else [])}
        result = solve(seqs,patterns,equal,different)
        print(boundary,mode,legacy,result["status"],flush=True)
        results.append(dict(boundary=boundary,mode=mode,legacy=legacy,**result))
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,results=results),indent=2)+"\n")


if __name__=="__main__":
    main()
