from hashlib import sha256
import json
from pathlib import Path
from random import Random

from run import N, replay, signature, witness

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WIDTH = 18
CAP = 20_000
FULL = (1<<N)-1


def search(pattern,k,shift):
    visits = 0
    domain = [FULL]*(max(pattern)+1)

    def visit(deck, live, heads, bits):
        nonlocal visits
        visits += 1
        t = len(bits)
        card = pattern[t]
        before = domain[card]
        domain[card] &= live[-1]
        answer = None
        if domain[card]:
            if t==len(pattern)-1:
                answer = witness(pattern,k,[(live,heads,bits)])
            else:
                cut = deck[-shift:]+deck[:-shift]
                next_live = live+(sum(1<<x for x in cut[:k]),)
                for bit in (0,1):
                    if visits>=CAP:
                        break
                    after = cut if bit==0 else cut[:k]+cut[k:][::-1]
                    answer = visit(after,next_live,heads+(after[:k],),bits+(bit,))
                    if answer is not None:
                        break
        domain[card] = before
        return answer

    deck = tuple(range(N))
    cert = visit(deck,((1<<k)-1,),(deck[:k],),())
    return ("SAT" if cert is not None else "UNKNOWN" if visits>=CAP else "UNSAT",visits,cert)


def patterns(rows,first):
    result = {}
    for name,row in rows.items():
        for i in range(first,len(row)-WIDTH+1):
            window = row[i:i+WIDTH]
            if len(set(window))<=WIDTH-5:
                result.setdefault(signature(window),(name,i,i+WIDTH))
    return result


def plants():
    rng = Random(55418)
    hashes = []
    for k,shift in ((4,27),(16,35),(41,41)):
        reset = rng.sample(range(N),N)
        classes = [rng.randrange(2) for _ in range(k)]
        hashes.append(sha256(bytes(reset+classes)).hexdigest())
        deck = reset.copy()
        row = []
        for _ in range(WIDTH):
            head = rng.randrange(k)
            row.append(deck[head])
            deck = deck[-shift:]+deck[:-shift]
            if classes[head]:
                deck[k:] = reversed(deck[k:])
        pattern = signature(row)
        status,_,cert = search(pattern,k,shift)
        assert status=="SAT",(k,shift,status)
        replay(pattern,k,shift,cert)
    assert search((0,0),1,2)[0]=="UNSAT"
    return hashes


if __name__=="__main__":
    planted = plants()
    corpus = ROOT/"data/corpus.json"
    parent = ROOT/"experiments/cut_reserve_reverse/result.json"
    rows = json.loads(corpus.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    prior = json.loads(parent.read_bytes())["results"]
    cache = {}
    results = {}
    for first in (0,1):
        tests = patterns(rows,first)
        assert tests==patterns({n:[(17*x+5)%N for x in r] for n,r in rows.items()},first)
        outcomes = {}
        for k,shift in prior[str(first)][1]:
            reflected = min(shift,N-shift)
            cases = []
            for motif in sorted(tests,key=lambda p:(max(p),p)):
                key = (k,reflected,motif)
                if key not in cache:
                    cache[key] = search(motif,k,reflected)
                status,visits,cert = cache[key]
                cases.append((tests[motif],status,visits,cert))
                if cert is not None:
                    bits,allocation = cert
                    if shift!=reflected:
                        allocation = [(card,(k-1-slot)%N) for card,slot in allocation]
                        cases[-1] = (tests[motif],status,visits,(bits,allocation))
                    replay(motif,k,shift,(bits,allocation))
                if status=="UNSAT":
                    break
            outcome = ("UNSAT" if cases[-1][1]=="UNSAT" else
                       "UNKNOWN" if any(c[1]=="UNKNOWN" for c in cases) else "SAT")
            outcomes[f"{k},{shift}"] = (outcome,cases)
        counts = {status:sum(a[0]==status for a in outcomes.values())
                  for status in ("SAT","UNSAT","UNKNOWN")}
        results[first] = dict(motifs=len(tests),counts=counts,outcomes=outcomes)
        print(first,len(tests),counts,flush=True)
    paths = (corpus,parent,HERE/"LONG_PLAN.md",HERE/"run.py",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"long_result.json").write_text(json.dumps(dict(results=results,hashes=hashes,
        planted=planted),separators=(",",":"))+"\n")
