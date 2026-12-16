from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
prior = json.loads((here/"result.json").read_bytes())
small = json.loads((here/"small.json").read_bytes())
for report in (prior,small):
    for p,h in report["hashes"].items():
        assert sha256((root/p).read_bytes()).hexdigest()==h
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
start,end = prior["local"]["window"]
window = rows[prior["local"]["panel"]][start:end]


def count(row,active):
    to_glyph = {}
    to_token = {}
    examined = 0
    deepest = 0

    def visit(i,left,right):
        nonlocal examined,deepest
        examined += 1
        deepest = max(i,deepest)
        if i==len(row):
            return 1
        total = 0
        symbol = row[i]
        for j,enabled in enumerate(right):
            if not enabled:
                continue
            token = left[j]
            if symbol in to_token and to_token[symbol]!=token:
                continue
            if token in to_glyph and to_glyph[token]!=symbol:
                continue
            fresh = token not in to_glyph
            if fresh:
                to_glyph[token]=symbol
                to_token[symbol]=token
            a = left[j:]+left[:j]
            b = right[j+1:]+right[:j+1]
            a.insert(41,a.pop(1))
            b.insert(38,b.pop(2))
            total += visit(i+1,a,b)
            if fresh:
                del to_glyph[token]
                del to_token[symbol]
        return total

    options = [i in active for i in range(83)]
    count = visit(0,list(range(83)),options)
    return count,examined,deepest


cases = list(zip(prior["triples"],prior["results"]["interior"]))
cases += [(c["active"],c) for c in small["cases"]]
for active,case in cases:
    solutions,nodes,deepest = count(window,active)
    assert solutions==0 and nodes==case["nodes"] and deepest==case["deepest"]
for active,case in zip(prior["triples"],prior["results"]["shared"]):
    assert count(rows["E1"][1:14],active)[0]==0
print("PASS: all 43 interior cases and both shared-prefix exclusions")
